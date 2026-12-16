"""Blind test: can the system find the bank's valuation without seeing it?

For each apartment in data/apartments_blind.json (facts only: no price, no bank figure, no listing link),
the LangChain agent reads the facts, chooses the inputs (building, condition, lift) and calls the price tool,
which searches live myhome.ge listings. Only then is the real bank figure taken from
data/bank_valuations.json and the gap graded. The apartment's own listing, its known relistings and any
repost the estimator recognises are kept out of the comparables.

Run:
  uv run python scripts/blind_test.py                 one by one: Enter = next, d = comparables, q = quit
  uv run python scripts/blind_test.py --all           all of them without stopping, 4 apartments at a time
  uv run python scripts/blind_test.py --only apt_039  one apartment
  uv run python scripts/blind_test.py --report        the summary of the latest run
Results go to data/blind_results/<run>.jsonl; a stopped run continues with --resume.
Photos: read from data/photos (scripts/download_photos.py), so a sold flat can still be tested. Each apartment's
renovation level is decided from its photos once and kept in data/photo_levels_subjects.json, so it is the same
in every run; --recheck-photos decides them again.
LangSmith: the apartments are the dataset "apartment-estimator-blind" (inputs: the blind facts; reference
outputs: the bank figure), and each --all run is an experiment on it ("Datasets & Experiments"), scored per
apartment (error %, within 5% / 10%, bank figure inside our range, seconds) and for the whole run (median
error, share within 10%, average lean). One-by-one runs are only traces, in project
"apartment-estimator-blind-test".
"""
import argparse
import copy
import threading
import json
import os
import statistics as st
import sys
import time
from datetime import datetime
from types import SimpleNamespace
from pathlib import Path

from langchain.agents import create_agent
from langchain.tools import tool

from apartment_estimator.estimate import (APPRAISAL_FACTOR, APPRAISAL_FACTOR_OLD, BEDROOM_CATEGORIES, SIZE_BANDS,
                                          bedroom_category, first_floor_kind, size_band)
from apartment_estimator.model import LITE_MODEL, get_model
from apartment_estimator import photos
from apartment_estimator.photos import assess_condition
from apartment_estimator import myhome, research, reposts, tools
from apartment_estimator import estimate as E
from apartment_estimator.tools import estimate_price
from apartment_estimator import pipeline
from apartment_estimator.pipeline import *  # noqa: F401,F403  (the pipeline, moved out on 16 Dec 2026)
from apartment_estimator.pipeline import DATA, facts_text, grade, run_one

# Facts the agent finds in a test are not the owner's: keep them out of data/owner_facts.jsonl
tools.save_owner_facts = lambda *a, **k: None

# Runs are traced and kept in Arize Phoenix (scripts/phoenix_log.py: free, on this machine). LangSmith only with
# --langsmith (its free plan's 5,000 traces a month ran out on 11 Dec 2026 and the user found its price too high):
# its own project then, so the test does not mix with other runs (.env keeps LangSmith tracing off)
os.environ["LANGSMITH_PROJECT"] = "apartment-estimator-blind-test"
os.environ["LANGSMITH_TRACING"] = "true" if "--langsmith" in sys.argv else "false"
# myhome.ge searches and listings reused for 12 hours (myhome._cached): the site's ~1 page a second made every run
# spend ~25 minutes re-downloading the same pages
os.environ.setdefault("MYHOME_CACHE_HOURS", "12")

DATASET = "apartment-estimator-blind"
RESULTS = DATA / "blind_results"



def sync_dataset(ls, blind, answers):
    """The LangSmith dataset: one example per apartment. Inputs are the blind facts only; the bank figure is
    the reference output, which the model never sees. Adds apartments not there yet; returns key -> example."""
    if ls.has_dataset(dataset_name=DATASET):
        dataset = ls.read_dataset(dataset_name=DATASET)
    else:
        dataset = ls.create_dataset(DATASET, description=(
            "Tbilisi apartments with a known bank valuation. Inputs: the listing's facts with every price, "
            "bank figure, link and contact removed. Reference output: the bank's valuation in USD."))
    def example(a):
        bank = answers[a["key"]]["bank"]
        return {"inputs": {"apartment": facts_text(a)},
                "outputs": {"bank_valuation": f"${bank['usd']:,.0f} ({bank['basis']})", "bank_usd": bank["usd"]},
                "metadata": {"key": a["key"], "neighbourhood": a["location"]["neighbourhood"],
                             "building": a["apartment"]["building"], "bank_basis": bank["basis"]}}

    have = {e.metadata.get("key"): e for e in ls.list_examples(dataset_id=dataset.id)}
    stale = [dict(id=have[a["key"]].id, **example(a)) for a in blind
             if a["key"] in have and have[a["key"]].inputs != example(a)["inputs"]]
    if stale:
        ls.update_examples(dataset_id=dataset.id, updates=stale)
    new = [example(a) for a in blind if a["key"] not in have]
    if new:
        ls.create_examples(dataset_id=dataset.id, examples=new)
    if stale or new:
        have = {e.metadata.get("key"): e for e in ls.list_examples(dataset_id=dataset.id)}
    return have


# Full results of the running experiment by apartment, for the scorers (outputs carry only the one-line answer)
RESULTS_BY_KEY = {}


def key_of(inputs):
    return inputs["apartment"].split(" · ", 1)[0]


def score_apartment(inputs, outputs, reference_outputs):
    """Per apartment: the % difference from the bank, and whether that is within 10%."""
    o = RESULTS_BY_KEY.get(key_of(inputs), {})
    if not o.get("estimate"):
        return {"results": [{"key": "failed", "score": 1, "comment": o.get("failed")}]}
    return {"results": [match_feedback(o), {"key": "diff_pct", "score": o["error_pct"]}, confidence_feedback(o)]}


CONFIDENCE_SCORE = {"high": 1.0, "medium": 0.5, "low": 0.0}


def confidence_feedback(o):
    """The confidence column: 1 high, 0.5 medium, 0 low; the comment says why it is not high."""
    problems = o.get("confidence_problems") or []
    return {"key": "confidence", "score": CONFIDENCE_SCORE.get(o.get("confidence")),
            "comment": f"{o.get('confidence')}: " + (", ".join(p.replace("_", " ") for p in problems) or "no problems")}


def match_feedback(o):
    """The coloured column: how close we came, whatever the direction. 1 = exactly the bank's figure (green),
    0 = 20% or more off (red); +7% and -7% get the same colour. The signed % is in the comment and diff_pct."""
    e = o["error_pct"]
    return {"key": "match", "score": round(max(0.0, 1 - abs(e) / 20), 2),
            "comment": f"{e:+.1f}% · estimate ${o['estimate']:,.0f} vs bank ${o['bank_usd']:,.0f} · {o['grade']}"}


def score_run(inputs, outputs, reference_outputs):
    """For the whole experiment: the targets agreed for the test."""
    found = [RESULTS_BY_KEY.get(key_of(i), {}) for i in inputs]
    errs = [o["error_pct"] for o in found if o.get("error_pct") is not None]
    if not errs:
        return {"results": [{"key": "estimated", "score": 0}]}
    return {"results": [
        {"key": "median_abs_error_pct", "score": round(st.median(abs(e) for e in errs), 1), "comment": "target ≤ 7"},
        {"key": "share_within_10pct", "score": round(sum(abs(e) <= 10 for e in errs) / len(errs), 2),
         "comment": "target ≥ 0.70"},
        {"key": "share_within_20pct", "score": round(sum(abs(e) <= 20 for e in errs) / len(errs), 2),
         "comment": "target ≥ 0.90"},
        {"key": "mean_lean_pct", "score": round(st.mean(errs), 1), "comment": "target within ±2; + = too high"},
        {"key": "estimated", "score": round(len(errs) / len(found), 2)},
        {"key": "share_within_3pct", "score": round(sum(abs(e) <= 3 for e in errs) / len(errs), 2)},
        {"key": "share_within_5pct", "score": round(sum(abs(e) <= 5 for e in errs) / len(errs), 2),
         "comment": "goal ≥ 0.95"},
        *confidence_metrics([o for o in found if o.get("error_pct") is not None]),
    ]}


def confidence_metrics(done):
    """Does the confidence match the results? Within 5% among high-confidence quotes, and how many get high."""
    high = [abs(o["error_pct"]) for o in done if o.get("confidence") == "high"]
    if not done:
        return []
    out = [{"key": "high_confidence_share", "score": round(len(high) / len(done), 2), "comment": "coverage"}]
    if high:
        out.append({"key": "high_confidence_within_5pct", "score": round(sum(e <= 5 for e in high) / len(high), 2),
                    "comment": "goal ≥ 0.95"})
    return out


def answer_line(o):
    """The one-line answer LangSmith shows in its Outputs column."""
    if not o.get("estimate"):
        return f"❌ no estimate: {o.get('failed')}"
    i = o["inputs"]
    return (f"{o['error_pct']:+.1f}%  {o['grade']} · ours ${o['estimate']:,.0f} vs bank ${o['bank_usd']:,.0f} · "
            f"{o['comparables']} comparables · "
            f"renovation {i['condition']}{' (photos)' if o.get('photo_level') == i['condition'] else ''}"
            f"{', no lift' if i['no_elevator'] else ''} · "
            f"confidence {o.get('confidence')}"
            + (f" ({', '.join(p.replace('_', ' ') for p in o.get('confidence_problems') or [])})"
               if o.get("confidence_problems") else "")
            + "".join(f"\nFound: {x}" for x in o.get("found") or [])
            + "".join(f"\nAsk the owner: {q}" for q in o.get("questions") or []))


def show(o, blind):
    a = blind["apartment"]
    print(f"\n{o['key']} · {o['neighbourhood']} · {a['area_m2']} m², floor {a['floor']}/{a['floors_total']}, "
          f"{a['building']}, {a['condition']}")
    if o["inputs"]:
        i = o["inputs"]
        print(f"  Model chose:      building {i['building']}, condition {i['condition']}, "
              f"no lift: {i['no_elevator']}")
        if o.get("photo_level"):
            print(f"  Photos:           {o['photo_level']} ({o['photo_confidence']}): {o['photo_reason']}")
    if o["failed"]:
        print(f"  ❌ No estimate: {o['failed']}")
    else:
        lo, hi = o["range"]
        print(f"  Our estimate:     ${o['estimate']:,.0f}  (±1.5%: ${lo:,.0f}–{hi:,.0f}, "
              f"{o['comparables']} comparables, {o['confidence']} confidence)")
    print(f"  Bank figure:      ${o['bank_usd']:,.0f}  ({o['bank_basis']})")
    if "error_pct" in o:
        print(f"  Error:            {o['error_pct']:+.1f}%  {o['grade']}"
              f"{'  · bank figure inside our range' if o['bank_in_range'] else ''}")
    removed = ", ".join(f"{x['id']} ({x['reason']})" for x in o["reposts_removed"]) or "none found"
    print(f"  Own listing / reposts kept out: {removed}")
    i = o.get("inputs") or {}
    same = f" · same flat: {len(o['same_flat_listings'])} listings" if o.get("same_flat_listings") else ""
    moved = {k: i.get(k) for k in ("description_street", "total_floors", "complex_name", "build_year", "legal_status",
                                   "balcony", "house_number") if i.get(k) not in (None, "")}
    print(f"  Research:         {', '.join(o.get('research') or []) or 'none'} → {moved or 'nothing new'}{same}")
    for x in o.get("found") or []:
        print(f"    found: {x}")
    for q in o.get("questions") or []:
        print(f"    ask the owner: {q}")
    print(f"  {o['seconds']} s · {o['url']}")


def show_comparables(o):
    for c in sorted(o["comparable_list"], key=lambda c: c["adjusted_usd_m2"]):
        print(f"    {c['area']} m², {c.get('bedrooms') or 'rooms unknown'}, floor {c['floor']}, {c['condition']}: "
              f"${c['ask_usd']:,} "
              f"(${c['ask_usd_m2']}/m² → ${c['adjusted_usd_m2']}/m²) {c['url']}")
        if c.get("photo_description"):
            print(f"      photos: {c['photo_description']}")


def report(path):
    rows = [json.loads(l) for l in path.read_text().splitlines() if l.strip()]
    done = [r for r in rows if "error_pct" in r]
    print(f"\nRun {path.stem}: {len(rows)} apartments, {len(done)} with an estimate, "
          f"{len(rows) - len(done)} failed")
    if not done:
        return
    errs = [r["error_pct"] for r in done]
    secs = [r["seconds"] for r in rows if r.get("seconds")]
    if secs:
        print(f"  Time: {st.median(secs) / 60:.1f} min per apartment (median), "
              f"slowest {max(secs) / 60:.1f} min")
    within = lambda p: sum(abs(e) <= p for e in errs) / len(errs) * 100
    print(f"  Typical error (median, ignoring direction): {st.median(abs(e) for e in errs):.1f}%   target ≤ 7%")
    print(f"  Within ±3%: {within(3):.0f}%   ±5%: {within(5):.0f}%   ±10%: {within(10):.0f}%   "
          f"±15%: {within(15):.0f}%   ±20%: {within(20):.0f}%   (goal: ±3-5% in 95%+ of cases)")
    print(f"  Average lean: {st.mean(errs):+.1f}% (target within ±2%; + means we estimate too high)")
    print(f"  Too high by >10%: {sum(e > 10 for e in errs)}   too low by >10%: {sum(e < -10 for e in errs)}")
    print(f"  Bank figure inside our range: {sum(r['bank_in_range'] for r in done)} of {len(done)}")
    # Size band and bedrooms come from the blind facts, so older runs get them too
    facts = {a["key"]: a["apartment"] for a in json.loads((DATA / "apartments_blind.json").read_text())["apartments"]}
    for r in done:
        x = facts.get(r["key"], {})
        r["size_band"] = size_band(x.get("area_m2") or r.get("area_m2"))
        r["bedrooms"] = bedroom_category(x.get("rooms"), x.get("bedrooms")) or "unknown"
    in_order = {"size_band": [b for _, _, b in SIZE_BANDS], "bedrooms": BEDROOM_CATEGORIES + ["unknown"]}
    for field in ("grade", "size_band", "bedrooms", "photo_level", "neighbourhood", "building", "bank_basis"):
        groups = {}
        for r in done:
            groups.setdefault(str(r.get(field)), []).append(r["error_pct"])
        print(f"\n  By {field.replace('_', ' ')}:")
        order = in_order.get(field)
        for name, es in sorted(groups.items(), key=lambda g: order.index(g[0]) if order and g[0] in order
                               else -len(g[1])):
            print(f"    {name:<22} {len(es):3}  median error {st.median(abs(e) for e in es):5.1f}%  "
                  f"lean {st.mean(es):+5.1f}%")
    # Is the confidence label right? Hit rate per level and how many flats get it (coverage)
    print("\n  By confidence (does it match the results?):")
    for level in ("high", "medium", "low"):
        es = [abs(r["error_pct"]) for r in done if r.get("confidence") == level]
        if es:
            print(f"    {level:<7} {len(es):3} flats ({len(es) / len(done):3.0%} of all) | within 3% "
                  f"{sum(e <= 3 for e in es) / len(es):4.0%} | within 5% {sum(e <= 5 for e in es) / len(es):4.0%} | "
                  f"within 10% {sum(e <= 10 for e in es) / len(es):4.0%} | median {st.median(es):4.1f}%")
    seen = {}
    for r in done:
        for code in r.get("confidence_problems") or []:
            seen.setdefault(code, []).append(abs(r["error_pct"]))
    for code, es in sorted(seen.items(), key=lambda g: -len(g[1])):
        print(f"    problem {code:<22} {len(es):3} flats | within 5% {sum(e <= 5 for e in es) / len(es):4.0%}")
    # What the research found (runs from 11 Dec 2026 on): which facts it changed, and the questions it left
    researched = [r for r in done if r.get("research") is not None]
    if researched:
        changed = {}
        for r in researched:
            i = r.get("inputs") or {}
            for k in ("description_street", "complex_name", "build_year", "legal_status", "balcony", "house_number"):
                if i.get(k) not in (None, ""):
                    changed.setdefault(k, []).append(abs(r["error_pct"]))
            if i.get("total_floors") != (facts.get(r["key"]) or {}).get("floors_total"):
                changed.setdefault("total_floors changed", []).append(abs(r["error_pct"]))
        print(f"\n  Research: {len(researched)} flats, {sum(len(r.get('questions') or []) for r in researched)} "
              f"questions for owners, {sum(bool(r.get('same_flat_listings')) for r in researched)} with reposts found")
        for k, es in sorted(changed.items(), key=lambda g: -len(g[1])):
            print(f"    {k:<22} {len(es):3} flats | within 5% {sum(e <= 5 for e in es) / len(es):4.0%}")
    worst = sorted(done, key=lambda r: -abs(r["error_pct"]))[:5]
    print("\n  Biggest misses: " + ", ".join(f"{r['key']} ({r['error_pct']:+.0f}%)" for r in worst))
    for r in worst:
        for q in r.get("questions") or []:
            print(f"    {r['key']} ask: {q}")
    failed = [r for r in rows if "error_pct" not in r]
    if failed:
        print("  Failed: " + ", ".join(f"{r['key']} ({r['failed']})" for r in failed))



def flat_list(answer):
    """Which of the three lists a flat is on (the user, 15 Dec 2026): locked (holdout), tuned (the flats the estimator
    was tuned on) or learning (everything else)."""
    return "locked" if answer.get("holdout") else "tuned" if answer.get("tuned") else "learning"


def run_list(path):
    """Which list a results file holds, by its name. Files from before 15 Dec 2026 without a suffix mixed learning
    and tuned flats."""
    return "locked" if path.stem.endswith("_holdout") else "tuned" if path.stem.endswith("_tuned") else "learning"

def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--all", action="store_true", help="run without stopping after each apartment")
    p.add_argument("--local", action="store_true", help="with --all: no Phoenix experiment or traces (results file only)")
    p.add_argument("--langsmith", action="store_true", help="with --all: a LangSmith experiment instead of Phoenix")
    p.add_argument("--only", nargs="+", metavar="KEY", help="only these apartments, e.g. apt_039")
    p.add_argument("--workers", type=int, default=12, help="apartments at once with --all (default 12)")
    p.add_argument("--resume", action="store_true", help="continue the latest run")
    p.add_argument("--report", action="store_true", help="show the summary of the latest run and stop")
    p.add_argument("--holdout", action="store_true",
                   help="test the locked list (holdout in bank_valuations.json) instead of the learning list: never tune "
                        "on it")
    p.add_argument("--tuned", action="store_true",
                   help="test the tuned list (tuned in bank_valuations.json: apt_001-apt_120 outside the locked list, the "
                        "flats the estimator was tuned on) instead of the learning list")
    p.add_argument("--recheck-photos", action="store_true",
                   help="decide each apartment's renovation level from its photos again, replacing the saved one")
    args = p.parse_args()
    pipeline.RECHECK_PHOTOS = args.recheck_photos

    if args.holdout and args.tuned:
        p.error("pick one list: --holdout or --tuned")
    wanted = "locked" if args.holdout else "tuned" if args.tuned else "learning"
    suffix = {"locked": "_holdout", "tuned": "_tuned", "learning": ""}[wanted]

    RESULTS.mkdir(exist_ok=True)
    # Each list's runs are kept apart, so tuning scripts that read the latest run never see the locked ones
    runs = sorted(r for r in RESULTS.glob("*.jsonl") if run_list(r) == wanted)
    if args.report:
        return report(runs[-1]) if runs else print("No runs yet.")
    path = runs[-1] if args.resume and runs else \
        RESULTS / f"{datetime.now():%Y-%m-%d_%H%M}{suffix}.jsonl"
    # Two runs started in the same minute must not share a file (it would mix their results and skip flats)
    n = 2
    while not args.resume and path.exists():
        path = RESULTS / f"{datetime.now():%Y-%m-%d_%H%M}-r{n}{suffix}.jsonl"
        n += 1
    done = {json.loads(l)["key"] for l in path.read_text().splitlines() if l.strip()} if path.exists() else set()

    blind = json.loads((DATA / "apartments_blind.json").read_text())["apartments"]
    answers = {e["blind_key"]: e for e in json.loads((DATA / "bank_valuations.json").read_text())["apartments"]}
    todo = [a for a in blind
            if a["location"]["city"] == "Tbilisi" and not a["notes"] and answers[a["key"]]["id"]
            and answers[a["key"]]["bank"]["usd"] and a["key"] not in done
            and flat_list(answers[a["key"]]) == wanted
            and (not args.only or a["key"] in args.only)]
    print(f"{len(todo)} apartments to test → {path.relative_to(DATA.parent)}")
    model = get_model(timeout=60)
    started = time.time()

    def attempt(a):
        try:
            return run_one(a, answers[a["key"]], model)
        except Exception as e:
            return {"key": a["key"], "listing_id": answers[a["key"]]["id"], "failed": f"{type(e).__name__}: {e}"}

    def record(o, a, n):
        print(f"\n[{n}/{len(todo)}] ", end="")
        if o.get("estimate") or "inputs" in o:
            show(o, a)
        else:
            print(f"{a['key']}  ❌ {o['failed']}")
        with path.open("a") as f:
            f.write(json.dumps(o, ensure_ascii=False) + "\n")

    if args.all and not args.langsmith:
        # A thread pool; with Phoenix running (and no --local), every flat is one trace in Phoenix and is logged to
        # a Phoenix experiment as soon as it is done (scripts/phoenix_log.py)
        from concurrent.futures import ThreadPoolExecutor
        from datetime import timezone
        import phoenix_log
        lock, counter = threading.Lock(), [0]
        exp = tracer = None
        if not args.local and phoenix_log.running():
            tracer = phoenix_log.trace()
            px = phoenix_log.client()
            ds, examples = phoenix_log.dataset(px, [a for a in blind if a["key"] in answers], answers)
            exp = phoenix_log.Experiment(px, ds, examples, [a["key"] for a in todo], f"blind {path.stem}",
                                         "Blind test: estimate each apartment's bank valuation from its facts alone.",
                                         {"appraisal_factor": APPRAISAL_FACTOR, "appraisal_factor_old": APPRAISAL_FACTOR_OLD, "model": os.environ.get("AI_MODEL"),
                                          "local_results": path.name, "flats": len(todo)})
            print(f"Phoenix experiment: {exp.url}", flush=True)
        elif not args.local:
            print("Phoenix is not running (start it: uv run phoenix serve): results file only", flush=True)

        def one(a):
            started = datetime.now(timezone.utc)
            trace_id = None
            if tracer:
                with tracer.start_as_current_span(f"blind {a['key']}") as span:
                    trace_id = format(span.get_span_context().trace_id, "032x")
                    o = attempt(a)
            else:
                o = attempt(a)
            if trace_id:
                o["trace_id"] = trace_id  # kept in the results file, so a re-upload keeps cost and tokens
            with lock:
                counter[0] += 1
                record(o, a, counter[0])
                RESULTS_BY_KEY[a["key"]] = o
            if exp:
                try:
                    exp.log(o, started, datetime.now(timezone.utc), trace_id)
                except Exception as e:
                    print(f"  (Phoenix: could not log {a['key']}: {type(e).__name__}: {e})", flush=True)

        print(f"{args.workers} apartments at a time · {'Phoenix' if exp else 'local'} run", flush=True)
        with ThreadPoolExecutor(args.workers) as pool:
            list(pool.map(one, todo))
        if exp:
            print(f"Phoenix experiment: {exp.url}", flush=True)
    elif args.all:
        # A LangSmith experiment on the dataset; several apartments at once, while myhome.ge still gets at
        # most myhome.PARALLEL pages at a time in all
        from langsmith import Client
        ls = Client()
        examples = sync_dataset(ls, blind, answers)
        by_key = {a["key"]: a for a in todo}
        lock, counter = threading.Lock(), [0]

        def target(inputs):
            a = by_key[key_of(inputs)]
            o = attempt(a)
            with lock:
                counter[0] += 1
                record(o, a, counter[0])
                RESULTS_BY_KEY[a["key"]] = o
            return {"answer": answer_line(o)}

        print(f"{args.workers} apartments at a time · LangSmith dataset {DATASET}", flush=True)
        ls.evaluate(target, data=[examples[a["key"]] for a in todo], evaluators=[score_apartment],
                    summary_evaluators=[score_run], experiment_prefix="blind", max_concurrency=args.workers,
                    description="Blind test: estimate each apartment's bank valuation from its facts alone.",
                    metadata={"appraisal_factor": APPRAISAL_FACTOR, "appraisal_factor_old": APPRAISAL_FACTOR_OLD, "model": os.environ.get("AI_MODEL"),
                              "local_results": path.name})
    else:
        for n, a in enumerate(todo, 1):
            print(f"\n{a['key']}: estimating…", flush=True)
            o = attempt(a)
            record(o, a, n)
            if n == len(todo):
                break
            while True:
                key = input("  [Enter] next · [d] comparables · [q] quit: ").strip().lower()
                if key == "d" and "comparable_list" in o:
                    show_comparables(o)
                    continue
                break
            if key == "q":
                break
    print(f"\nWall-clock time for this session: {(time.time() - started) / 60:.1f} min")
    for name, u in photos.USAGE.items():
        print(f"Photo checks with {name}: {u['calls']} calls, {u['input_tokens']:,} input tokens, "
              f"{u['output_tokens']:,} output tokens")
    print(f"Comparables with a photo level in the cache: {len(photos.LevelCache().data):,}")
    report(path)


if __name__ == "__main__":
    sys.exit(main())

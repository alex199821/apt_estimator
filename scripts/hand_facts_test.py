"""Price the flats the user filled in by hand (scripts/hand_facts.py) twice on one market: with our facts and theirs.

    .venv/bin/python scripts/hand_facts_test.py [--repeats 3] [--out NAME]

Both prices use the same live listings, read once, so only the typed facts differ. The AI appraiser (a quarter of the
price) varies a little from call to call, so each version is priced --repeats times and averaged. Versions:
  ours        the facts of the last full run
  yours       the same with the typed answers in place of ours
  yours+notes the typed notes also go to the AI appraiser
One answer at a time is priced too, without the AI appraiser, to see which answer does what.
"Not sure" and blanks keep our value. Results: data/version_test/hand_facts/NAME.json.
"""
import argparse
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
import json
import os
from pathlib import Path
import statistics as st
import sys
import threading

from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parents[1]
load_dotenv(ROOT / ".env")
os.environ["LANGSMITH_TRACING"] = "false"
sys.path[:0] = [str(ROOT / "scripts"), str(ROOT / "src")]
import blind_test as BT  # noqa: E402
from apartment_estimator import tools  # noqa: E402

RUNS = [f"2026-12-13_{x}" for x in ("0215", "0242", "0250", "0251", "0345")]  # the later one counts
ANSWERS = "hand_facts_112.json"
OLD = {"old_tbilisi", "soviet"}
ERAS = {"1992_1999": "before 2000", "2000_2012": "2000-2012", "2013_2019": "2013-2019", "2020": "2020 or later"}


def changes(ours, facts):
    """{answer: {input: value}}: what each typed answer changes in our inputs; only real changes."""
    out = {}
    def put(name, **new):
        new = {k: v for k, v in new.items() if ours.get(k) != v}
        if new:
            out[name] = new
    age, quality = facts.get("age"), facts.get("quality")
    building = ours["building"]
    if age in OLD:
        building = "old"
        put("age", building="old", building_era=None, building_class=None)
    elif age in ERAS:
        building = "new"
        put("age", building="new", building_era=ERAS[age])
    if quality in ("economy", "premium") and building == "new":
        put("quality", building_class=quality, poor_build=False)
    elif quality == "comfort" and building == "new":  # "Normal": ordinary or good, our photo reading may say which
        put("quality", building_class="business" if ours.get("building_class") == "business" else "comfort", poor_build=False)
    elif quality == "poor" and building == "new":
        put("quality", poor_build=True)
    if facts.get("condition") not in (None, "unsure"):
        put("condition", condition=facts["condition"], photo_confidence="high")
        if "condition" in out and "condition" not in out["condition"]:
            del out["condition"]  # the same level: not a change
    if facts.get("lift") in ("yes", "no"):
        put("lift", no_elevator=facts["lift"] == "no")
    if facts.get("balcony") in ("yes", "no"):
        put("balcony", balcony=facts["balcony"] == "yes")
    if facts.get("first_floor") not in (None, "unsure") and ours["floor"] == 1:
        put("first_floor", first_floor=facts["first_floor"])
    special = set(facts.get("special") or [])
    if special:
        put("special", duplex="duplex" in special, attic="attic" in special, half_basement="half_basement" in special,
            extension="extension" in special, exclusive_floor="whole_floor" in special)
    for field in ("complex_name", "street", "house_number", "neighbourhood"):
        if facts.get(field):
            put(field, **{field: facts[field]})
    for field in ("floor", "total_floors"):
        if str(facts.get(field) or "").isdigit():
            put(field, **{field: int(facts[field])})
    return out


def brief(blind, row, args, facts=None, notes=False):
    """The flat for the AI appraiser, as in blind_test.appraiser_brief, with the typed facts in place of ours."""
    building = {**blind, "apartment": {**blind["apartment"], "building": args["building"]}}
    lines = [BT.facts_text(building), f"renovation from its photos: {args['condition']}"
             + ("" if facts and args["condition"] != row["inputs"]["condition"] else f" ({row.get('photo_reason')})")]
    if args["building"] == "new" and (args.get("building_era") or args.get("building_class")):
        lines.append(f"building from its photos: {args.get('building_era') or 'era unclear'}, "
                     f"{args.get('building_class') or 'unclear'} class")
    if args.get("complex_name"):
        lines.append(f"complex (from the research): {args['complex_name']}")
    if args.get("description_street"):
        lines.append(f"street the description gives: {args['description_street']}")
    found = " ".join(row.get("found") or [])
    if found and "$" not in found:
        lines.append("what the research found about the building: " + found[:1500])
    if notes and facts.get("notes"):
        lines.append("a person who looked at the photos and knows the city says: " + facts["notes"])
    return "\n".join(lines)


def freeze_market():
    """Every search and listing read once, so all versions see the same market; no owner facts saved."""
    c = tools.client()
    search, memo, locks, guard = c.search, {}, {}, threading.Lock()

    def once(*key):
        with guard:
            lock = locks.setdefault(key, threading.Lock())
        with lock:
            if key not in memo:
                memo[key] = search(*key)
        return json.loads(json.dumps(memo[key]))
    c.search = once
    tools.save_owner_facts = lambda *a, **k: None


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--repeats", type=int, default=3)
    p.add_argument("--out", default="112")
    p.add_argument("--no-ai", action="store_true", help="without the AI appraiser: no Google sign-in needed, no notes")
    a = p.parse_args()
    facts = {k: v for k, v in json.loads((ROOT / "data" / ANSWERS).read_text()).items() if v.get("done")}
    rows = {r["key"]: r for run in RUNS for r in map(json.loads, open(ROOT / "data" / "blind_results" / f"{run}.jsonl"))
            if r.get("inputs")}
    blinds = {b["key"]: b for b in json.loads((ROOT / "data" / "apartments_blind.json").read_text())["apartments"]}
    bank = {b["blind_key"]: b for b in json.loads((ROOT / "data" / "bank_valuations.json").read_text())["apartments"]}
    freeze_market()

    def price(key, args, text=None):
        own = [bank[key]["id"], *bank[key].get("duplicate_listings", []), *(rows[key].get("same_flat_listings") or [])]
        own = list(dict.fromkeys(int(i) for i in own if str(i).isdigit()))
        _, r = tools.estimate_price.func(**args, appraiser_brief=text, exclude_listing_ids=own)
        if not r.get("ok"):
            return None
        return {"error": (r["bank_appraisal"] / bank[key]["bank"]["usd"] - 1) * 100, "usd": r["bank_appraisal"],
                "comparables": r["comparables_used"], "appraiser": (r.get("appraiser") or {}).get("factor"),
                "note": r.get("appraiser_error")}

    def one(key):
        row = rows[key]
        blind = None if a.no_ai else BT.corrected(blinds[key], bank[key])[0]
        ours = {k: v for k, v in row["inputs"].items()}
        ours["poor_build"] = bool(ours.get("poor_build"))
        ch = changes(ours, facts[key])
        yours = dict(ours)
        for new in ch.values():
            yours |= new
        versions = {"ours": (ours, False), "yours": (yours, False), "yours+notes": (yours, True)}
        out = {"key": key, "bank_usd": bank[key]["bank"]["usd"], "changes": ch, "notes": facts[key].get("notes"),
               "saved_run": row["error_pct"], "one_at_a_time": {}}
        out["plain"] = {v: price(key, args) for v, (args, _) in versions.items() if v != "yours+notes"}
        for name, new in ch.items():
            out["one_at_a_time"][name] = price(key, {**ours, **new})
        for v, (args, notes) in versions.items():
            if a.no_ai:
                out[v] = out["plain"].get(v)
                continue
            text = brief(blind, row, args, None if v == "ours" else facts[key], notes)
            got = [x for x in (price(key, args, text) for _ in range(a.repeats)) if x]
            out[v] = {"error": st.mean(x["error"] for x in got), "each": [round(x["error"], 1) for x in got],
                      "comparables": got[0]["comparables"], "notes": [x["note"] for x in got if x["note"]]} if got else None
        print(key, {v: out[v] and round(out[v]["error"], 1) for v in versions}, flush=True)
        return out

    with ThreadPoolExecutor(6) as pool:
        results = list(pool.map(one, facts))
    path = ROOT / "data" / "version_test" / "hand_facts" / f"{a.out}.json"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(results, ensure_ascii=False, indent=1))
    for v in ("ours", "yours", "yours+notes"):
        e = [abs(r[v]["error"]) for r in results if r[v]]
        if not e:
            continue
        print(f"{v:12s} n={len(e)} mean {st.mean(e):.1f} median {st.median(e):.1f} within 5/10/20%:",
              *(sum(x <= t + 1e-6 for x in e) for t in (5, 10, 20)))
    print("answers that changed something:", Counter(n for r in results for n in r["changes"]))


if __name__ == "__main__":
    main()

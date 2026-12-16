"""Blind runs as Arize Phoenix experiments (free, local; replaced LangSmith on 11 Dec 2026: its free plan's 5,000
traces a month ran out and the user found its per-trace price too high).

Phoenix runs on this machine: `uv run phoenix serve` (or the "phoenix" entry in .claude/launch.json), UI at
http://localhost:6006, data in ~/.phoenix. scripts/blind_test.py --all traces every flat into it (one trace per flat:
the agent, the photo checks, the appraiser) and logs each flat to an experiment on the dataset
"apartment-estimator-blind" as soon as it is done, with its scores. A saved run can be uploaded afterwards:

    uv run python scripts/phoenix_log.py data/blind_results/2026-12-11_1555.jsonl
"""
import json
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

import httpx

ROOT = Path(__file__).resolve().parents[1]
URL = "http://localhost:6006"
DATASET = "apartment-estimator-blind"
PROJECT = "apartment-estimator-blind-test"


def running():
    try:
        return httpx.get(URL + "/healthz", timeout=3).status_code == 200
    except Exception:
        return False


def client():
    from phoenix.client import Client
    return Client(base_url=URL)


def trace(project=PROJECT):
    """Send LangChain's calls to Phoenix (OpenInference): a tracer for the per-flat parent span."""
    from phoenix.otel import register
    provider = register(project_name=project, endpoint=URL + "/v1/traces", auto_instrument=True, batch=True,
                        verbose=False)
    return provider.get_tracer("blind-test")


def example_input(a):
    """The flat as Phoenix shows it: short labelled fields instead of one long text (display only: the agent reads
    the facts from data/apartments_blind.json)."""
    x, loc = a["apartment"], a["location"]
    shown = ("area_m2", "floor", "floors_total", "building", "condition")
    out = {
        "flat": " · ".join(str(v) for v in (
            a["key"], loc["neighbourhood"], f"{x['area_m2']} m²", f"floor {x['floor']}/{x['floors_total']}",
            f"{x['building']} building", x.get("condition")) if v and "None" not in str(v)),
        "address": ", ".join(v for v in (loc.get("address"), loc.get("district")) if v),
        "listed": a.get("posted"),
        "details": " · ".join(f"{k.replace('_', ' ')}: {v}" for k, v in x.items()
                              if v not in (None, "", []) and k not in shown) or None,
        "features": ", ".join(k if v is True else f"{k}: {v}" for k, v in (a.get("features") or {}).items()) or None,
        "furniture and appliances": ", ".join(a.get("amenities") or []) or None,
        "description": " / ".join(line.strip() for d in (a["description"].get("en"), a["description"].get("ka"))
                                  if d for line in d.splitlines() if line.strip()) or None,
    }
    return {k: v for k, v in out.items() if v}


def example_output(answers, key):
    bank = answers[key]["bank"]
    return {"bank": f"${bank['usd']:,.0f} ({bank['basis']})", "bank_usd": bank["usd"]}


def result_output(o):
    """A flat's result as Phoenix shows it in the output column."""
    if not o.get("estimate"):
        return {"result": "❌ no estimate", "why": str(o.get("failed"))}
    out = {"result": f"{o['grade']} {o['error_pct']:+.1f}%",
           "ours": f"${o['estimate']:,.0f}", "bank": f"${o['bank_usd']:,.0f}",
           "confidence": o.get("confidence") + (f" ({', '.join(p.replace('_', ' ') for p in o['confidence_problems'])})"
                                                if o.get("confidence_problems") else "") if o.get("confidence") else None,
           "comparables": o.get("comparables"), "building class": o.get("building_class"),
           "poor-quality building": (f"yes, price x{o['poor_build']}: {o['build_quality']['evidence']}"
                                     if o.get("poor_build") and isinstance(o.get("build_quality"), dict) else None),
           "found": o.get("found") or None, "ask the owner": o.get("questions") or None}
    return {k: v for k, v in out.items() if v is not None}


def dataset(c, blind, answers):
    """The dataset: one example per flat; inputs are the blind facts, the bank figure is the reference output.
    Adds flats not there yet. Returns (dataset, key -> example id)."""
    try:
        ds = c.datasets.get_dataset(dataset=DATASET)
    except Exception:
        ds = None
    have = {}
    if ds is not None:
        have = {e["metadata"].get("key"): e["id"] for e in ds.examples}
    new = [a for a in blind if a["key"] not in have]
    if new:
        args = dict(inputs=[example_input(a) for a in new], outputs=[example_output(answers, a["key"]) for a in new],
                    metadata=[{"key": a["key"], "neighbourhood": a["location"]["neighbourhood"],
                               "building": a["apartment"]["building"],
                               "bank_basis": answers[a["key"]]["bank"]["basis"]} for a in new])
        if ds is None:
            ds = c.datasets.create_dataset(name=DATASET, dataset_description=(
                "Tbilisi apartments with a known bank valuation. Inputs: the listing's facts with every price, bank "
                "figure, link and contact removed. Reference output: the bank's valuation in USD."), **args)
        else:
            ds = c.datasets.add_examples_to_dataset(dataset=DATASET, **args)
        have = {e["metadata"].get("key"): e["id"] for e in ds.examples}
    return ds, have


def graphql(query, **variables):
    r = httpx.post(URL + "/graphql", json={"query": query, "variables": variables}, timeout=30).json()
    if r.get("errors"):
        raise RuntimeError(r["errors"][0]["message"])
    return r["data"]


def split_for(keys, examples):
    """A split holding exactly these flats, so the experiment shows only them (not "No Run" for every other flat
    in the dataset). Splits are named by their flats and reused."""
    import hashlib
    keys = sorted(k for k in keys if k in examples)
    if len(keys) <= 8:
        name = f"{len(keys)} flats: " + " ".join(k.removeprefix("apt_") for k in keys)
    else:
        name = f"{len(keys)} flats · " + hashlib.sha1(" ".join(keys).encode()).hexdigest()[:6]
    found = graphql("query($n:[String!]){datasetSplits(names:$n){edges{node{id name}}}}", n=[name])
    if not found["datasetSplits"]["edges"]:
        graphql("mutation($i:CreateDatasetSplitWithExamplesInput!){createDatasetSplitWithExamples(input:$i)"
                "{datasetSplit{id}}}", i={"name": name, "color": "#7c4dff",
                                         "exampleIds": [examples[k] for k in keys]})
    return name


class Experiment:
    """One blind run in Phoenix: log(o) posts a flat's result and its scores as soon as it is done. Shows only the
    run's flats (a split of them)."""

    def __init__(self, c, ds, examples, keys, name, description, metadata):
        self.c, self.examples = c, examples
        self.exp = c.experiments.create(dataset_id=ds.id, experiment_name=name, experiment_description=description,
                                        experiment_metadata=metadata, splits=[split_for(keys, examples)])
        self.url = c.experiments.get_experiment_url(dataset_id=ds.id, experiment_id=self.exp["id"]) + "&view=list"

    def log(self, o, started=None, ended=None, trace_id=None):
        example = self.examples.get(o["key"])
        if not example:
            return
        ended = ended or datetime.now(timezone.utc)
        started = started or ended - timedelta(seconds=o.get("seconds") or 0)
        ok = o.get("error_pct") is not None and o.get("estimate")
        run = self.c.experiments.log_run(experiment_id=self.exp["id"], dataset_example_id=example,
                                         output=result_output(o), start_time=started, end_time=ended,
                                         trace_id=trace_id or o.get("trace_id"),
                                         error=None if ok else str(o.get("failed") or "no estimate"))
        if not ok:
            return
        e = float(o["error_pct"])
        scores = {"error_pct": (e, None), "abs_error_pct": (abs(e), None),
                  "within_3pct": (float(abs(e) <= 3), None), "within_5pct": (float(abs(e) <= 5), None),
                  "within_10pct": (float(abs(e) <= 10), None), "within_20pct": (float(abs(e) <= 20), None),
                  "confidence": (None, o.get("confidence"))}
        for name, (score, label) in scores.items():
            self.c.experiments.log_evaluation(experiment_run_id=run["id"], name=name, score=score, label=label)


def upload(path):
    """Upload a saved run (data/blind_results/<run>.jsonl) as an experiment."""
    sys.path.insert(0, str(ROOT / "scripts"))
    import blind_test as B
    rows = [json.loads(line) for line in open(path)]
    blind = {a["key"]: a for a in json.loads((ROOT / "data/apartments_blind.json").read_text())["apartments"]}
    answers = {a["blind_key"]: a for a in json.loads((ROOT / "data/bank_valuations.json").read_text())["apartments"]}
    rows = [r for r in rows if r["key"] in blind and r["key"] in answers]
    c = client()
    ds, examples = dataset(c, [blind[r["key"]] for r in rows], answers)
    exp = Experiment(c, ds, examples, [r["key"] for r in rows], f"blind {Path(path).stem}",
                     "Uploaded from the saved results file.", {"local_results": Path(path).name})
    for r in rows:
        exp.log(r)
    print(f"{len(rows)} flats -> {exp.url}")


if __name__ == "__main__":
    if not running():
        sys.exit(f"Phoenix is not running at {URL}: start it with `uv run phoenix serve`.")
    for p in sys.argv[1:]:
        upload(p)

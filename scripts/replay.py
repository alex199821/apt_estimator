"""Re-price every test flat offline, in seconds, from the market crawl (data/market_full.json.gz) with the inputs a
saved blind run used (its research, photo levels, eras, street and complex), so a pricing rule can be tried on all
flats against the bank figures without a live run. The crawl stands in for the live search (one day older).

    uv run python scripts/replay.py                       # baseline: the replay against the saved run
    uv run python scripts/replay.py --run 2026-12-11_1444

Used as a module: rows(run) gives each flat's subject and its crawl listings; price(row, **changes) re-prices one.
The bank figure is read only to score: never by the pricing.
"""
import argparse
import gzip
import json
import ast
import statistics as st
import sys
from collections import defaultdict
from functools import lru_cache
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from apartment_estimator import estimate as E, myhome, photos, tools  # noqa: E402

RESULTS = ROOT / "data" / "blind_results"
SEARCH_PAGES = 2  # the live search: 2 pages of 24 per condition


def lit(v):
    try:
        return ast.literal_eval(v) if isinstance(v, str) else v
    except Exception:
        return v


@lru_cache
def crawl():
    by_urban = defaultdict(list)
    for x in json.load(gzip.open(ROOT / "data" / "market_full.json.gz"))["listings"]:
        if not x.get("usd") or not x.get("area"):
            continue
        by_urban[x["urban_id"]].append({
            "id": x["id"], "area": x["area"], "floor": x.get("floor"), "total_floors": x.get("total_floors"),
            "status_id": x.get("status_id"), "room": x.get("room"), "bedroom": x.get("bedroom"),
            "project_id": x.get("project_id"), "street_id": x.get("street_id"), "condition_id": x.get("condition_id"),
            "price_from": x.get("price_from"), "comment": x.get("text"), "address": x.get("address"),
            "last_updated": x.get("last_updated"),
            "price": {"2": {"price_total": x["usd"], "price_square": x["usd_m2"]}}})
    return by_urban


def search(urban_id, area, live_like=True):
    """The crawl's listings a live search would return: the neighbourhood, +-30% m2, a condition given; with
    live_like the newest 2 pages per condition only (as the live search reads)."""
    found = [dict(x) for x in crawl().get(urban_id, [])
             if area * (1 - E.AREA_RANGE) <= x["area"] <= area * (1 + E.AREA_RANGE) and x.get("condition_id") in myhome.CONDITIONS]
    if live_like:
        by_condition = defaultdict(list)
        for x in sorted(found, key=lambda x: x.get("last_updated") or "", reverse=True):
            by_condition[x["condition_id"]].append(x)
        found = [x for xs in by_condition.values() for x in xs[:24 * SEARCH_PAGES]]
    tools.label_first_floors(found)
    eras = tools.era_cache()
    for x in found:
        hit = eras.get(x["id"])
        if hit:
            x["era"], x["building_class"] = hit["era"], hit["building_class"]
    return found


SUBJECT_FIELDS = set(E.Subject.__dataclass_fields__)


def rows(run="2026-12-11_1444", eras=None):
    """Each priced flat of a saved run: its key, bank figure, the run's own error, and the subject as priced."""
    eras = eras if eras is not None else (json.loads((ROOT / "data" / "photo_era_subjects_v2.json").read_text())
                                          if (ROOT / "data" / "photo_era_subjects_v2.json").exists() else {})
    out = []
    for line in open(RESULTS / f"{run}.jsonl"):
        r = json.loads(line)
        if "error_pct" not in r or not r.get("inputs"):
            continue
        i = dict(lit(r["inputs"]))
        res = {k: lit(r.get(k)) for k in ("street_from_description", "building_from_complex", "reposts_removed",
                                            "same_flat_listings")}
        urban = myhome.URBAN_IDS.get(str(i["neighbourhood"]).strip().lower())
        try:
            urban = int(i["neighbourhood"])
        except ValueError:
            pass
        street_id = i.get("street_id")
        moved = res["street_from_description"]
        if isinstance(moved, dict):
            urban, street_id = moved["urban_id"], moved["street_id"]
        building = "new" if res["building_from_complex"] not in (None, "None") else i["building"]
        era = eras.get(r["key"]) or {}
        exclude = {int(r["listing_id"])} | {int(x) for x in res["same_flat_listings"] or []} | {
            int(x["id"]) for x in res["reposts_removed"] or []}
        subject = {k: v for k, v in i.items() if k in SUBJECT_FIELDS}
        subject |= {"urban_id": urban, "street_id": street_id, "building": building,
                    "first_floor": i.get("first_floor") if i["floor"] == 1 else None}
        if building == "new" and era:
            subject |= {"building_era": era["era"] if era["era"] != "unclear" else None,
                        "building_class": era["building_class"] if era["building_class"] != "unclear" else None}
        else:
            subject |= {"building_era": None, "building_class": None}
        out.append({"key": r["key"], "bank": float(r["bank_usd"]), "run_error": float(r["error_pct"]),
                    "run_estimate": float(r["estimate"]), "subject": subject, "exclude": exclude, "urban": urban})
    return out


def price(row, live_like=True, **subject_changes):
    s = E.Subject(**{**row["subject"], **subject_changes}, exclude_ids=set(row["exclude"]))
    result = E.estimate(search(row["urban"], s.area, live_like), s)
    return result


def error(row, result):
    return (result["bank_appraisal"] / row["bank"] - 1) * 100 if result.get("ok") else None


def score(errors):
    a = [abs(x) for x in errors if x is not None]
    n = len(a)
    return (f"n={n} median {st.median(a):4.1f}%  ±3% {sum(x <= 3 for x in a):3d}  ±5% {sum(x <= 5 for x in a):3d} "
            f"({sum(x <= 5 for x in a) / n:.0%})  ±10% {sum(x <= 10 for x in a):3d} ({sum(x <= 10 for x in a) / n:.0%})"
            f"  lean {st.median([x for x in errors if x is not None]):+.1f}")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--run", default="2026-12-11_1444")
    ap.add_argument("--all-listings", action="store_true", help="every crawl listing, not the newest 2 pages")
    a = ap.parse_args()
    R = rows(a.run)
    errs, runs = [], []
    for r in R:
        res = price(r, live_like=not a.all_listings)
        e = error(r, res)
        errs.append(e)
        runs.append(r["run_error"])
        if e is None or abs(e - r["run_error"]) > 3:
            print(f"  {r['key']} run {r['run_error']:+6.1f}  replay {e if e is None else round(e, 1)}")
    print("saved run:", score(runs))
    print("replay:   ", score(errs))

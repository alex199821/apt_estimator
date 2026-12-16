"""The income method, as Georgian bank appraisers use it beside the market method (an appraiser to the user, 11 Dec
2026: "the market method compares similar flats; the income method, what income the flat can generate and the
capitalization rate in the surrounding area; weighting them gives the market value").

For each test flat: its monthly rent from comparable rentals (data/rent_full.json.gz, scripts/crawl_market.py --rent:
the same neighbourhood, +-30% m2, the same building type, reposts merged), capitalized at the area's rate (the
median of annual rent / sale price, measured on the crawls at the city, district or neighbourhood level), then
weighted with the market value (scripts/replay.py). Prints the scores; the weight is chosen by leave-one-out.

    uv run python scripts/income_method.py [--run 2026-12-11_1444]
"""
import argparse
import gzip
import json
import math
import statistics as st
import sys
from collections import defaultdict
from functools import lru_cache
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "scripts"))

import replay as P  # noqa: E402
from apartment_estimator import estimate as E  # noqa: E402

RENT_AREA = 0.30
SEARCHES = ROOT / "data" / "income"  # one rental search per test flat: data/income/<key>.json
RENT_PAGES = 5
RENOVATED = (1, 2)  # condition ids a flat is rented in (new or old renovation); rentals without one are taken too


def dedupe(rows):
    seen, out = set(), []
    for x in rows:
        k = (x["urban_id"], x.get("street_id"), round(x.get("area") or 0), x.get("floor"), x.get("total_floors"),
             round(x.get("usd") or 0, -1))
        if k not in seen:
            seen.add(k)
            out.append(x)
    return out


def rent_search(key, urban, area, status, client=None):
    """Flats for rent (monthly) like this one: its neighbourhood, +-30% m2, its building type (saved per flat)."""
    path = SEARCHES / f"{key}.json"
    if path.exists():
        return json.loads(path.read_text())
    from apartment_estimator import myhome
    client = client or myhome.Client()
    params = {"deal_types": 2, "real_estate_types": 1, "cities": 1, "currency_id": 2, "urbans": urban,
              "statuses": status, "area_from": round(area * (1 - RENT_AREA)), "area_to": round(area * (1 + RENT_AREA))}
    found, seen = [], set()
    for page in range(1, RENT_PAGES + 1):
        rows = myhome.parse_search(client.get("/en/real-estate/", {**params, "page": page}))
        new = [x for x in rows if x["id"] not in seen]
        seen.update(x["id"] for x in new)
        found += [{"id": x["id"], "urban_id": urban, "street_id": x.get("street_id"), "area": x.get("area"),
                   "floor": x.get("floor"), "total_floors": x.get("total_floors"), "status_id": x.get("status_id"),
                   "condition_id": x.get("condition_id"), "usd": ((x.get("price") or {}).get("2") or {}).get("price_total"),
                   "district_name": x.get("district_name")} for x in new]
        if len(rows) < 24 or not new:
            break
    SEARCHES.mkdir(exist_ok=True)
    path.write_text(json.dumps(found, ensure_ascii=False))
    return found


@lru_cache
def rentals():
    rows = [x for f in SEARCHES.glob("*.json") for x in json.loads(f.read_text())]
    rows = [x for x in rows if x.get("usd") and x.get("area") and 2 <= x["usd"] / x["area"] <= 80
            and (x.get("floor") or 0) > 0 and x.get("status_id") in (1, 2)]
    by = defaultdict(list)
    for x in dedupe(rows):
        by[x["urban_id"]].append(x)
    return by


@lru_cache
def sales():
    rows = json.load(gzip.open(ROOT / "data/market_full.json.gz"))["listings"]
    rows = [x for x in rows if x.get("usd_m2") and (x.get("floor") or 0) > 0 and not x.get("price_from")
            and x.get("status_id") in (1, 2) and x.get("condition_id") in RENOVATED]
    by = defaultdict(list)
    for x in dedupe(rows):
        by[x["urban_id"]].append(x)
    return by


@lru_cache
def districts():
    d = {}
    for by in (sales(), rentals()):
        for u, xs in by.items():
            for x in xs:
                if x.get("district_name"):
                    d[u] = x["district_name"]
    return d


def local_yield(row):
    """(gross yield of the flat's own rental and sale comparables, monthly rent $/m2, rentals, sales): the median
    rent of its rental search (data/income/<key>.json) x 12 over the median asking $/m2 of renovated flats for sale
    in the same neighbourhood, building type and +-30% m2 (the crawl)."""
    s = row["subject"]
    status = 2 if s["building"] == "new" else 1
    path = SEARCHES / f"{row['key']}.json"
    if not path.exists():
        return None
    rents = [x["usd"] / x["area"] for x in dedupe(json.loads(path.read_text()))
             if x.get("usd") and x.get("area") and 2 <= x["usd"] / x["area"] <= 80 and (x.get("floor") or 0) > 0]
    lo, hi = s["area"] * (1 - RENT_AREA), s["area"] * (1 + RENT_AREA)
    sale = [x["usd_m2"] for x in sales().get(row["urban"], []) if x["status_id"] == status and lo <= x["area"] <= hi]
    if len(rents) < 5 or len(sale) < 5:
        return None
    rent = st.median(rents)
    return rent * 12 / st.median(sale), rent, len(rents), len(sale)


def score(errors):
    return P.score(errors)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--run", default="2026-12-11_1444")
    a = ap.parse_args()
    rows = P.rows(a.run, eras={})
    data = []
    for r in rows:
        res = P.price(r)
        y = local_yield(r)
        if not res.get("ok") or not y:
            continue
        data.append({"key": r["key"], "bank": r["bank"], "market": res["bank_appraisal"], "yield": y[0], "rent": y[1],
                     "rentals": y[2], "status": r["subject"]["building"], "urban": r["urban"],
                     "district": districts().get(r["urban"])})
    print(f"{len(data)} of {len(rows)} flats with 5+ rentals and 5+ sales to compare")
    for status in ("new", "old"):
        ys = [d["yield"] for d in data if d["status"] == status]
        if ys:
            print(f"  {status} buildings: gross yield median {st.median(ys):.1%} (range {min(ys):.1%}-{max(ys):.1%})")
    import numpy as np
    for level in ("city", "district"):
        for d in data:
            peers = [x["yield"] for x in data if x["status"] == d["status"] and x is not d and
                     (level == "city" or x["district"] == d["district"])]
            if len(peers) < 5:
                peers = [x["yield"] for x in data if x["status"] == d["status"] and x is not d]
            d[f"q_{level}"] = d["yield"] / st.median(peers)
        q = np.log([d[f"q_{level}"] for d in data])
        resid = np.log([d["bank"] / d["market"] for d in data])
        print(f"cap rate by {level}: corr(log yield/cap, log bank/market) = {np.corrcoef(q, resid)[0, 1]:+.2f}")
        print("   market only          ", score([(d["market"] / d["bank"] - 1) * 100 for d in data]))
        for w in (0.1, 0.2, 0.3, 0.4, 0.5):
            print(f"   market x (yield/cap)^{w}", score([(d["market"] * d[f"q_{level}"] ** w / d["bank"] - 1) * 100 for d in data]))
        errs = []
        for i, d in enumerate(data):
            rest = data[:i] + data[i + 1:]
            best = min((sum(abs(math.log(x["market"] * x[f"q_{level}"] ** w / x["bank"])) for x in rest), w)
                       for w in [k / 20 for k in range(13)])[1]
            errs.append((d["market"] * d[f"q_{level}"] ** best / d["bank"] - 1) * 100)
        print("   leave-one-out weight ", score(errs))

"""Build data/street_levels.json from the full crawl (scripts/crawl_market.py): each listing's asking $/m2
against its neighbourhood's median for the same building type, condition and size band, per street; and the
street names seen in addresses, so an address can be turned into a street ID. See src/apartment_estimator/streets.py.

    uv run python scripts/street_levels.py            # build the table
    uv run python scripts/street_levels.py --fit      # also re-price the latest blind run with it
    uv run python scripts/street_levels.py --fit --run 2026-12-10_1424   # ... or a chosen one
"""
import argparse
from collections import Counter
from datetime import date
import gzip
import json
from pathlib import Path
import statistics as st
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from apartment_estimator import streets  # noqa: E402
from apartment_estimator.estimate import floor_factor, size_band  # noqa: E402

DATA = Path(__file__).resolve().parents[1] / "data"
MIN_CELL = 5  # listings a neighbourhood x type x condition x size cell needs before it is a yardstick


def build():
    crawl = json.loads(gzip.decompress((DATA / "market_full.json.gz").read_bytes()))
    seen, rows = set(), []
    for x in crawl["listings"]:  # reposts: same neighbourhood, street, m2, floor, floors and price to $1,000
        key = (x["urban_id"], x["street_id"], round(x["area"] or 0), x["floor"], x["total_floors"], round(x["usd"] or 0, -3))
        if key in seen or not x.get("usd_m2") or x.get("price_from") or (x.get("floor") or 0) <= 0:
            continue
        seen.add(key)
        rows.append({**x, "per_m2": x["usd_m2"] / floor_factor(x["floor"], x["total_floors"])})
    cells = {}
    for x in rows:
        cells.setdefault((x["urban_id"], x["status_id"], x["condition_id"], size_band(x["area"])), []).append(x["per_m2"])
    medians = {k: st.median(v) for k, v in cells.items() if len(v) >= MIN_CELL}
    table, names = {}, Counter()
    for x in rows:
        m = medians.get((x["urban_id"], x["status_id"], x["condition_id"], size_band(x["area"])))
        if not (m and x.get("street_id")):
            continue
        table.setdefault(f"{x['urban_id']}:{x['street_id']}", []).append(
            [x["id"], x["area"], x["floor"], x["total_floors"], round(x["per_m2"] / m, 4)])
        name = streets.normalise(x.get("address"))
        if name:
            names[(x["urban_id"], name, x["street_id"])] += 1
    best = {}
    for (u, name, sid), n in names.items():  # a name seen under several street IDs: the most common one
        if n > best.get((u, name), (0, None))[0]:
            best[(u, name)] = (n, sid)
    districts = Counter((x["urban_id"], x.get("district_name")) for x in rows if x.get("district_name"))
    district = {}
    for (u, d), n in districts.most_common():  # each neighbourhood's district, as most of its listings give it
        district.setdefault(str(u), d)
    out = {"built": date.today().isoformat(), "crawled": crawl["crawled"], "listings": sum(map(len, table.values())),
           "streets": table, "names": {f"{u}|{name}": sid for (u, name), (n, sid) in best.items()},
           "districts": district}
    streets.TABLE.write_text(json.dumps(out, ensure_ascii=False))
    sizes = [len(v) for v in table.values()]
    print(f"{len(rows):,} listings after reposts; {out['listings']:,} with a yardstick, on {len(table):,} streets "
          f"({sum(s >= 10 for s in sizes)} with 10+ listings); {len(out['names']):,} street names -> "
          f"{streets.TABLE}")
    streets.table.cache_clear()


def fit(run=None):
    """Re-price a blind run (default: the latest) with street levels (several weights), on the first 74 and on
    the rest. Use a run made without street levels: on one made with them the levels would count twice."""
    from apartment_estimator.estimate import Subject
    path = DATA / "blind_results" / f"{run}.jsonl" if run else sorted((DATA / "blind_results").glob("2026-*.jsonl"))[-1]
    res = {r["key"]: r for r in (json.loads(l) for l in path.read_text().splitlines() if l.strip()) if "error_pct" in r}
    ans = {a["blind_key"]: a for a in json.loads((DATA / "bank_valuations.json").read_text())["apartments"]}
    blind = {a["key"]: a for a in json.loads((DATA / "apartments_blind.json").read_text())["apartments"]}
    from apartment_estimator.myhome import URBAN_IDS

    def score(e):
        a = [abs(x) for x in e]
        return (f"median {st.median(a):4.1f}%  ±5% {sum(x <= 5 for x in a) / len(a):3.0%}  ±10% "
                f"{sum(x <= 10 for x in a) / len(a):3.0%}  ±20% {sum(x <= 20 for x in a) / len(a):3.0%}  lean {st.mean(e):+5.1f}%")
    found = {}
    for k, r in res.items():
        i = r["inputs"]; u = URBAN_IDS.get(i["neighbourhood"].strip().lower())
        sid = blind[k]["location"].get("street_id") or streets.street_id_for(u, blind[k]["location"]["address"])
        subj = Subject(area=i["area"], floor=i["floor"], total_floors=i["total_floors"], building=i["building"],
                       condition=i["condition"], exclude_ids={ans[k]["id"], *ans[k].get("duplicate_listings", [])})
        found[k] = (u, sid, subj)
    print(f"{path.name}: {sum(1 for u, s, _ in found.values() if s)} of {len(res)} have a known street, "
          f"{sum(1 for u, s, j in found.values() if streets.street_level(u, s, j))} have listings on it")
    first = [k for k in res if int(k[4:]) <= 74]; rest = [k for k in res if int(k[4:]) > 74]
    print(f"{'as run':<20} first 74: {score([res[k]['error_pct'] for k in first])} | rest: {score([res[k]['error_pct'] for k in rest])}")
    for shrink in (3, 5, 10):
        for weight in (0.5, 0.75, 1.0):
            def err(k):
                u, s, j = found[k]
                lv = streets.street_level(u, s, j, shrink, weight)
                return ((1 + res[k]["error_pct"] / 100) * (lv["factor"] if lv else 1) - 1) * 100
            print(f"shrink {shrink:<2} weight {weight:<4} first 74: {score([err(k) for k in first])} | rest: {score([err(k) for k in rest])} | all: {score([err(k) for k in res])}")


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--fit", action="store_true")
    p.add_argument("--run", help="blind run to re-price, e.g. 2026-12-10_1424 (default: the latest)")
    a = p.parse_args()
    build()
    if a.fit:
        fit(a.run)

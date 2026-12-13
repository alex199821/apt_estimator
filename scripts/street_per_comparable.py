# uv run python scripts/street_per_comparable.py 2026-12-10_1803   (a blind run whose comparables to re-price)
# Street correction per comparable (no double counting) vs one factor on the neighbourhood median, re-priced on
# the comparables a blind run actually used. Comparable street IDs come from the full crawl.
import gzip, json, statistics as st, sys
from types import SimpleNamespace
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT / "src"))
from apartment_estimator import streets
from apartment_estimator.estimate import Subject
from apartment_estimator.myhome import URBAN_IDS
RUN = sys.argv[1]
crawl = {x["id"]: x for x in json.loads(gzip.decompress((ROOT / "data/market_full.json.gz").read_bytes()))["listings"]}
R = {x["key"]: x for x in (json.loads(l) for l in open(ROOT / f"data/blind_results/{RUN}.jsonl") if l.strip()) if "error_pct" in x}
A = {a["blind_key"]: a for a in json.load(open(ROOT / "data/bank_valuations.json"))["apartments"]}
B = {a["key"]: a for a in json.load(open(ROOT / "data/apartments_blind.json"))["apartments"]}
def lvl(u, sid, who, shrink=5):
    x = streets.street_level(u, sid, who, shrink, 1.0); return x["level"] if x else 1.0
def score(e):
    a = [abs(x) for x in e]
    return f"median {st.median(a):4.1f}%  ±5% {sum(x<=5 for x in a)/len(a):4.0%}  ±10% {sum(x<=10 for x in a)/len(a):4.0%}  ±20% {sum(x<=20 for x in a)/len(a):4.0%}  lean {st.mean(e):+5.1f}%"
found = total = same = 0
rows = {}
for k, r in R.items():
    i = r["inputs"]; u = URBAN_IDS.get(i["neighbourhood"].strip().lower()); sid = B[k]["location"].get("street_id")
    subj = Subject(area=i["area"], floor=i["floor"], total_floors=i["total_floors"], building=i["building"], condition=i["condition"],
                   exclude_ids={A[k]["id"], *A[k].get("duplicate_listings", [])})
    Ls = lvl(u, sid, subj)
    comps = []
    for c in r["comparable_list"]:
        total += 1; x = crawl.get(c["id"])
        if x: found += 1
        f, t = (int(v) if v.lstrip("-").isdigit() else None for v in str(c["floor"]).split("/"))
        csid = x["street_id"] if x else None
        same += csid == sid and sid is not None
        Lc = lvl(x["urban_id"], csid, SimpleNamespace(exclude_ids={c["id"]}, floor=f, total_floors=t, area=c["area"] or 0)) if x else 1.0
        comps.append((c["adjusted_usd_m2"], Lc, csid == sid and sid is not None))
    k_bank = r["bank_usd"]; mult = i["area"] * 0.94 * (0.92 if i["floor"] == 1 else 1)
    rows[k] = (comps, Ls, k_bank, mult)
print(f"{RUN}: {len(R)} flats, {total} comparables, {found/total:.0%} found in the crawl, {same/total:.1%} on the flat's own street")
def err(k, method, w=0.5):
    comps, Ls, bank, mult = rows[k]
    if method == "neighbourhood": m = st.median(c[0] for c in comps)
    elif method == "one factor": m = st.median(c[0] for c in comps) * Ls ** w
    else: m = st.median(c[0] * (Ls / c[1]) ** w for c in comps)
    return (round(m * mult, -3) / bank - 1) * 100
first = [k for k in rows if int(k[4:]) <= 74]; rest = [k for k in rows if int(k[4:]) > 74]
for method in ("neighbourhood", "one factor", "per comparable"):
    for w in ((0.5,) if method == "neighbourhood" else (0.5, 0.75, 1.0)):
        e = {k: err(k, method, w) for k in rows}
        print(f"{method:<15} weight {w:<4}  all: {score(list(e.values()))} | first 74: {score([e[k] for k in first])} | rest: {score([e[k] for k in rest])}")

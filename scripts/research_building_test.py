# Offline (11 Dec 2026): price each flat of a research run from the building the research identified (street, house number,
# floors), in place of the street factor. Building level = median of its listings' ratios to their neighbourhood
# cell (street_levels.json rows), blended with the street as K pseudo-listings, to the power W.
import json, re, statistics as st, sys
sys.path.insert(0, str(__import__("pathlib").Path(__file__).resolve().parents[1] / "src"))
from apartment_estimator import streets, research
from apartment_estimator.myhome import URBAN_IDS
ROOT = str(__import__("pathlib").Path(__file__).resolve().parents[1] / "data") + "/"
RUN = sys.argv[1] if len(sys.argv) > 1 else "2026-12-11_1257"
R = {x["key"]: x for x in (json.loads(l) for l in open(ROOT + f"blind_results/{RUN}.jsonl") if l.strip()) if x.get("error_pct") is not None}
A = {a["blind_key"]: a for a in json.load(open(ROOT + "bank_valuations.json"))["apartments"]}
B = {a["key"]: a for a in json.load(open(ROOT + "apartments_blind.json"))["apartments"]}
T = streets.table()["streets"]
crawl = {x["id"]: x for x in research.crawl()}
names = research.read_names()

def num(s):
    m = re.match(r"\s*(\d+)\s*([a-zა-ჰ])?", str(s or "").lower())
    return m.group(1) if m else None

def house_of(lid):
    x = crawl.get(lid) or {}
    return num((names.get(str(lid)) or {}).get("house_number")) or num(research.house_number(x.get("address")))

def place(r):
    k = r["key"]; s = r.get("street_from_description")
    if s:
        return s["urban_id"], s["street_id"]
    return URBAN_IDS.get(r["inputs"]["neighbourhood"].strip().lower()), B[k]["location"].get("street_id")

def plan(r, need_house=True, floors_tol=0):
    k, i = r["key"], r["inputs"]
    u, sid = place(r)
    rows = T.get(f"{u}:{sid}") or []
    own = {A[k]["id"], *A[k].get("duplicate_listings", []), *(r.get("same_flat_listings") or [])}
    H = num(i.get("house_number"))
    if need_house and not H:
        return None
    out = [x for x in rows if x[0] not in own and abs((x[3] or 0) - i["total_floors"]) <= floors_tol
           and not (x[2] == i["floor"] and abs((x[1] or 0) - i["area"]) <= 3)
           and (not H or house_of(x[0]) == H)]
    return out

def price(r, rows, K=5, W=0.75, minimum=1, agree=0.08):
    """New estimate, or None when the building does not apply."""
    if not rows or len(rows) < minimum or (r.get("complex") or {}).get("applied"):
        return None
    sl = r.get("street_level") or {}
    old_f = sl.get("factor") or 1.0
    street_level = sl.get("level") or 1.0
    ratios = [x[4] for x in rows]
    med = st.median(ratios)
    n = len(ratios)
    if n >= 3:
        q = st.quantiles(ratios, n=4)
        if (q[2] - q[0]) / med > 2 * agree:
            n = n / 2
    level = (n * med + K * street_level) / (n + K)
    return r["estimate"] / old_f * level ** W

def stats(es):
    a = [abs(e) for e in es]
    return (f"median {st.median(a):4.1f}% | ±3% {sum(x<=3 for x in a)/len(a):3.0%} | ±5% {sum(x<=5 for x in a)/len(a):3.0%} | "
            f"±10% {sum(x<=10 for x in a)/len(a):3.0%} | ±20% {sum(x<=20 for x in a)/len(a):3.0%} | lean {st.mean(es):+.1f}%")

base = {k: r["error_pct"] for k, r in R.items()}
print(f"{RUN}: {len(R)} flats | baseline {stats(list(base.values()))}")
for need_house in (True, False):
    for tol in (0,):
        for K, W in ((5, 0.5), (5, 0.75), (3, 0.75), (5, 1.0), (2, 1.0), (0, 1.0)):
            new, used, better, worse = {}, [], 0, 0
            for k, r in R.items():
                rows = plan(r, need_house, tol)
                e = price(r, rows, K, W) if rows is not None else None
                if e is None:
                    new[k] = base[k]; continue
                new[k] = round((e / A[k]["bank"]["usd"] - 1) * 100, 1)
                used.append(k)
                better += abs(new[k]) < abs(base[k]) - 0.5; worse += abs(new[k]) > abs(base[k]) + 0.5
            print(f"house {'needed' if need_house else 'or street+floors'} K={K} W={W}: {len(used):3} flats priced from the building "
                  f"({better} better, {worse} worse) | {stats(list(new.values()))}")
            if need_house and K == 5 and W == 0.75:
                for k in sorted(used, key=lambda k: abs(new[k]) - abs(base[k])):
                    rows = plan(R[k], True, 0)
                    print(f"     {k}: {base[k]:+.1f} → {new[k]:+.1f}  ({len(rows)} listings, house {R[k]['inputs'].get('house_number')}, "
                          f"{R[k]['inputs']['total_floors']} floors, median ratio {st.median(x[4] for x in rows):.3f}, street {(R[k].get('street_level') or {}).get('level')})")

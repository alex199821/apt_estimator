# Same-building listings for each test flat (same neighbourhood, street, number of floors and building type) in the
# full crawl, priced like comparables (estimate.select + adjust), blended with the run's estimate.
import gzip, json, statistics as st, sys
from difflib import SequenceMatcher
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT / "src"))
from apartment_estimator import streets
from apartment_estimator.estimate import Subject, select, adjust, usd, _plain, APPRAISAL_FACTOR, BANK_FIRST_FLOOR
from apartment_estimator.myhome import URBAN_IDS
RUN = sys.argv[1] if len(sys.argv) > 1 else "2026-12-10_1803"
crawl = json.loads(gzip.decompress((ROOT / "data/market_full.json.gz").read_bytes()))["listings"]
idx = {}
for x in crawl:
    if x.get("street_id") and x.get("total_floors"):
        l = {**x, "comment": x.get("text"), "price": {"2": {"price_total": x["usd"], "price_square": x["usd_m2"]}}}
        idx.setdefault((x["urban_id"], x["street_id"], x["total_floors"], x["status_id"]), []).append(l)
raw = json.load(open(ROOT / "data/listings_raw.json"))
R = {x["key"]: x for x in (json.loads(l) for l in open(ROOT / f"data/blind_results/{RUN}.jsonl") if l.strip()) if "error_pct" in x}
A = {a["blind_key"]: a for a in json.load(open(ROOT / "data/bank_valuations.json"))["apartments"]}
B = {a["key"]: a for a in json.load(open(ROOT / "data/apartments_blind.json"))["apartments"]}

LOOKALIKE = {}
def lookalike_of(k, c): return LOOKALIKE[k](c)
def building(k):
    """(subject, same-building comparables after the estimator's own filters, look-alikes removed)."""
    r = R[k]; i = r["inputs"]; u = URBAN_IDS.get(i["neighbourhood"].strip().lower()); sid = B[k]["location"].get("street_id")
    own = [raw[str(j)] for j in [A[k]["id"], *A[k].get("duplicate_listings", [])] if str(j) in raw]
    subj = Subject(area=i["area"], floor=i["floor"], total_floors=i["total_floors"], building=i["building"], condition=i["condition"],
                   no_elevator=i.get("no_elevator") or False, rooms=i.get("rooms"), bedrooms=i.get("bedrooms"), street_id=sid, urban_id=u,
                   exclude_ids={A[k]["id"], *A[k].get("duplicate_listings", [])}, own_listings=own)
    status = {"old": 1, "new": 2}.get(i["building"])
    cands = idx.get((u, sid, i["total_floors"], status), [])
    mine = [_plain(o.get("comment"))[:600] for o in own]
    my_price = [usd(o)[0] for o in own if usd(o)[0]]
    def lookalike(c):  # a repost of the subject on another floor label: same text, or same size at the same price
        t = _plain(c.get("comment"))[:600]
        if t and any(m and SequenceMatcher(None, t, m).ratio() >= 0.5 for m in mine): return True
        return abs((c["area"] or 0) - subj.area) <= 3 and any(abs(c["usd"] / p - 1) <= 0.03 for p in my_price if c.get("usd"))
    comps, _ = select([c for c in cands if not lookalike(c)], subj)
    LOOKALIKE[k] = lookalike
    return subj, comps

def current_level(k):
    r = R[k]; base = st.median(c["adjusted_usd_m2"] for c in r["comparable_list"])
    subj, _ = building(k) if False else (None, None)
    return base

def score(e):
    a = [abs(x) for x in e]
    return f"median {st.median(a):4.1f}%  ±5% {sum(x<=5 for x in a)/len(a):4.0%}  ±10% {sum(x<=10 for x in a)/len(a):4.0%}  ±20% {sum(x<=20 for x in a)/len(a):4.0%}  lean {st.mean(e):+5.1f}%"

if __name__ == "__main__":
    data = {}
    for k, r in R.items():
        subj, comps = building(k)
        i = r["inputs"]; mult = i["area"] * APPRAISAL_FACTOR * (BANK_FIRST_FLOOR if i["floor"] == 1 else 1)
        base = st.median(c["adjusted_usd_m2"] for c in r["comparable_list"])
        lv = streets.street_level(subj.urban_id, subj.street_id, subj)
        N = base * (lv["factor"] if lv else 1)                       # neighbourhood x street, $/m2
        bl = [adjust(c, subj) for c in comps]
        data[k] = (N, bl, mult, r["bank_usd"])
    n = [len(v[1]) for v in data.values()]
    print(f"{RUN}: same-building listings found for {sum(x > 0 for x in n)} of {len(n)} flats; 3+: {sum(x >= 3 for x in n)}, 10+: {sum(x >= 10 for x in n)}; median {st.median(n)}")
    def err(k, kk, min_n=1, cap=None):
        N, bl, mult, bank = data[k]
        if len(bl) >= min_n and bl:
            Bm = st.median(bl); m = len(bl) if cap is None else min(len(bl), cap)
            L = (m * Bm + kk * N) / (m + kk)
        else: L = N
        return (round(L * mult, -3) / bank - 1) * 100
    first = [k for k in data if int(k[4:]) <= 74]; rest = [k for k in data if int(k[4:]) > 74]
    print(f"{'current (street factor)':<30} all: {score([err(k, 1e9) for k in data])} | first 74: {score([err(k, 1e9) for k in first])} | rest: {score([err(k, 1e9) for k in rest])}")
    for kk in (2, 4, 8, 16):
        for min_n in (1, 3):
            print(f"{'building blend k=' + str(kk) + ', min ' + str(min_n):<30} all: {score([err(k, kk, min_n) for k in data])} | first 74: {score([err(k, kk, min_n) for k in first])} | rest: {score([err(k, kk, min_n) for k in rest])}")
    with_b = [k for k in data if len(data[k][1]) >= 3]
    print(f"\nflats with 3+ same-building listings ({len(with_b)}): current {score([err(k, 1e9) for k in with_b])}")
    print(f"{'':>45} building only: {score([err(k, 0) for k in with_b])}")
    print(f"{'':>45} blend k=4:     {score([err(k, 4) for k in with_b])}")
    for k in sorted(data, key=lambda k: -abs(R[k]['error_pct'])):
        N, bl, mult, bank = data[k]
        if bl and (abs(R[k]["error_pct"]) > 12 or len(bl) >= 10):
            print(f"   {k} {R[k]['neighbourhood']:<16} {len(bl):3} in building | current {err(k, 1e9):+6.1f}%  building only {err(k, 0):+6.1f}%  blend k=4 {err(k, 4):+6.1f}%")

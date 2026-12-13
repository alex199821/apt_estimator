# Same building, identified: same complex name (not just the developer's name) or same house number on the same
# street, with the same number of floors and building type. Then priced like comparables and blended.
import gzip, json, re, statistics as st, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import building_same_street_test as bt          # crawl index, run, subjects, look-alike filter
import building_names as bn         # Gemini extraction + cache
from apartment_estimator.estimate import select, adjust, APPRAISAL_FACTOR, BANK_FIRST_FLOOR
from apartment_estimator import streets
from apartment_estimator.model import get_model
from apartment_estimator.myhome import URBAN_IDS
def norm(s): return re.sub(r"[^0-9a-zა-ჰа-я²]+", "", (s or "").lower().replace("²", "2"))
def number(addr):
    m = [x for x in re.findall(r"\b(\d{1,3}[ა-ჰa-z]?)\b", addr or "") if x != "0"]; return m[-1] if m else None
by_urban_floors = {}
for key, ls in bt.idx.items():
    u, sid, tf, status = key
    by_urban_floors.setdefault((u, tf, status), []).extend(ls)
R, A, B = bt.R, bt.A, bt.B
me = {k: bn.cache.get(str(A[k]["id"])) or {} for k in R}
plan = {}
for k, r in R.items():
    subj, _ = bt.building(k)
    status = {"old": 1, "new": 2}.get(subj.building)
    info = me[k]; name = info.get("complex_name"); dev = info.get("developer")
    generic = not name or norm(name) == norm(dev) or len(norm(name)) < 4
    street = bt.idx.get((subj.urban_id, subj.street_id, subj.total_floors, status), [])
    named = []
    if not generic:
        vs = {norm(v) for v in [name, *info.get("name_variants", [])] if len(norm(v)) >= 4}
        named = [c for c in by_urban_floors.get((subj.urban_id, subj.total_floors, status), []) if any(v in norm(c.get("text")) for v in vs)]
    plan[k] = (subj, {c["id"]: c for c in street + named}, generic)
todo = {cid: c for _, cands, _ in plan.values() for cid, c in cands.items()}
print(f"candidate listings to read: {len(todo)}", flush=True)
bn.extract([(cid, c.get("address"), c.get("text")) for cid, c in todo.items()], get_model(name="google_genai:gemini-3.5-flash-lite", timeout=120))
def same_building(k, c):
    subj, _, generic = plan[k]; mi = me[k]; ci = bn.cache.get(str(c["id"])) or {}
    if mi.get("block") and ci.get("block") and norm(mi["block"]) != norm(ci["block"]) and not generic: pass  # blocks of one complex: keep
    if not generic and ci.get("complex_name"):
        mv = {norm(v) for v in [mi["complex_name"], *mi.get("name_variants", [])] if len(norm(v)) >= 4}
        cv = {norm(v) for v in [ci["complex_name"], *ci.get("name_variants", [])] if len(norm(v)) >= 4}
        if mv & cv or any(a in b or b in a for a in mv for b in cv): return "name"
    mn = mi.get("house_number") or number(B[k]["location"].get("address"))
    cn = ci.get("house_number") or number(c.get("address"))
    if mn and cn and c.get("street_id") == subj.street_id and norm(mn) == norm(cn): return "number"
    return None
data = {}
for k, r in R.items():
    subj, cands, generic = plan[k]
    matched = [c for c in cands.values() if same_building(k, c)]
    comps, _ = bt.select([c for c in matched if not bt.lookalike_of(k, c)], subj) if hasattr(bt, "lookalike_of") else select(matched, subj)
    i = r["inputs"]; mult = i["area"] * APPRAISAL_FACTOR * (BANK_FIRST_FLOOR if i["floor"] == 1 else 1)
    base = st.median(c["adjusted_usd_m2"] for c in r["comparable_list"])
    lv = streets.street_level(subj.urban_id, subj.street_id, subj)
    data[k] = (base * (lv["factor"] if lv else 1), [adjust(c, subj) for c in comps], mult, r["bank_usd"], len(matched))
json.dump({k: {"n": len(v[1]), "levels": v[1]} for k, v in data.items()}, open(str(Path(__file__).resolve().parents[1] / "data" / "building_matches.json"), "w"))
n = [len(v[1]) for v in data.values()]
print(f"identified buildings with listings: {sum(x > 0 for x in n)} of {len(n)}; 3+: {sum(x >= 3 for x in n)}")
def err(k, kk):
    N, bl, mult, bank, _ = data[k]
    L = (len(bl) * st.median(bl) + kk * N) / (len(bl) + kk) if bl else N
    return (round(L * mult, -3) / bank - 1) * 100
first = [k for k in data if int(k[4:]) <= 74]; rest = [k for k in data if int(k[4:]) > 74]
for kk, name in [(1e9, "current (street factor)"), (1, "building blend k=1"), (2, "building blend k=2"), (4, "building blend k=4"), (8, "building blend k=8")]:
    print(f"{name:<26} all: {bt.score([err(k, kk) for k in data])} | first 74: {bt.score([err(k, kk) for k in first])} | rest: {bt.score([err(k, kk) for k in rest])}")
for k in sorted(data, key=lambda k: -len(data[k][1])):
    N, bl, mult, bank, nm = data[k]
    if bl: print(f"   {k} {str(R[k]['neighbourhood']):<18} {str(me[k].get('complex_name') or 'no. ' + str(me[k].get('house_number'))):<22} {len(bl):3} in building | current {err(k, 1e9):+6.1f}%  k=2 {err(k, 2):+6.1f}%  building only {err(k, 0):+6.1f}%")

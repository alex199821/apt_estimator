# Premium flats priced from premium complexes nearby (the user's idea, 11 Dec 2026): a directory of complexes
# from the full crawl (complex names read by Gemini, scripts/building_names.py --crawl), each complex's class from
# its own listings (asking level against its neighbourhood for the same condition and size, and how many of its
# listings call it premium), then a flat in a premium complex is priced from listings in premium complexes of
# its neighbourhood instead of the whole neighbourhood. The flat's own listings and look-alikes never count.
#
#     uv run python scripts/premium_complex_test.py 2026-12-10_1803
import gzip, json, re, statistics as st, sys
from collections import defaultdict
from pathlib import Path
RUN_ARGS = sys.argv[1:]; sys.argv = sys.argv[:2]
sys.path.insert(0, str(Path(__file__).resolve().parent))
import building_same_street_test as bt          # run, subjects, look-alike filter, score
import building_names as bn
from difflib import SequenceMatcher
from apartment_estimator.estimate import _plain, usd, select, adjust, floor_factor, size_band, OUTLIER, APPRAISAL_FACTOR, BANK_FIRST_FLOOR
from apartment_estimator import streets
from apartment_estimator.myhome import URBAN_IDS
INV = {v: k for k, v in URBAN_IDS.items()}
ROOT = Path(__file__).resolve().parents[1]
PREMIUM = re.compile(r"premium|business[- ]class|prestigious|elite|luxury|pool|პრემიუმ|ბიზნეს კლას|ელიტ|აუზ|премиум|элит|бизнес", re.I)
def norm(s): return re.sub(r"[^0-9a-zა-ჰа-я²]+", "", (s or "").lower().replace("²", "2"))

# 1. Listings, reposts dropped, each with its asking level against its neighbourhood x type x condition x size cell
crawl = json.loads(gzip.decompress((ROOT / "data/market_full.json.gz").read_bytes()))["listings"]
seen, rows = set(), []
for x in crawl:
    key = (x["urban_id"], x["street_id"], round(x["area"] or 0), x["floor"], x["total_floors"], round(x["usd"] or 0, -3))
    if key in seen or not x.get("usd_m2") or x.get("price_from") or (x.get("floor") or 0) <= 0: continue
    seen.add(key); rows.append({**x, "per_m2": x["usd_m2"] / floor_factor(x["floor"], x["total_floors"])})
cells = defaultdict(list)
for x in rows: cells[(x["urban_id"], x["status_id"], x["condition_id"], size_band(x["area"]))].append(x["per_m2"])
med = {k: st.median(v) for k, v in cells.items() if len(v) >= 5}
for x in rows:
    m = med.get((x["urban_id"], x["status_id"], x["condition_id"], size_band(x["area"])))
    x["ratio"] = x["per_m2"] / m if m else None
    x["comment"] = x.get("text"); x["price"] = {"2": {"price_total": x["usd"], "price_square": x["usd_m2"]}}

# 2. Complexes: the complex name Gemini read (Latin letters), developer-only names dropped. Spellings merged only
#    when nearly identical (Filigri / Filigree, Monolith Green / Monolith Green City): merging through every variant
#    a listing gives joins different complexes that one listing mentions together (Filigree "near White Square").
BLOCK = re.compile(r"(\s+(\d+|[a-zA-Zა-ჰ]|i{1,3}|iv|block\s*\w+|ბლოკი?\s*\w+|კორპუსი?\s*\w+))+$", re.I)
def primary(info):
    """The complex's name: Latin spelling (Gemini sometimes gives the Georgian one), block numbers dropped."""
    name = info.get("complex_name") or ""
    if not re.search(r"[A-Za-z]", name):
        name = next((v for v in info.get("name_variants", []) if re.search(r"[A-Za-z]", v)), name)
    p = norm(BLOCK.sub("", name.strip()))
    return p if len(p) >= 5 and p != norm(info.get("developer")) else None
def same_name(p, q):
    """Spellings of one complex: Filigree / Filigreen / Filigrini, White Square / White Square Mindeli."""
    a, b = sorted((p, q), key=len)
    prefix = next((i for i, (x, y) in enumerate(zip(a, b)) if x != y), len(a))
    return (SequenceMatcher(None, a, b).ratio() >= 0.88 or (prefix >= 6 and prefix >= 0.75 * len(a) and len(b) - len(a) <= 3)
            or (len(a) >= 8 and b.startswith(a)))
named = []
for x in rows:
    if x["status_id"] != 2: continue
    info = bn.cache.get(str(x["id"]))
    p = primary(info) if info else None
    if p: named.append((x, p))
count = defaultdict(int)
for _, p in named: count[p] += 1
canon, roots = {}, []
for q in sorted(count, key=lambda q: -count[q]):
    canon[q] = next((p for p in roots if min(len(p), len(q)) >= 6 and same_name(p, q)), q)
    if canon[q] == q: roots.append(q)
def find(v): return canon.get(v)
complex_of = {x["id"]: canon[p] for x, p in named}
members = defaultdict(list)
for x, p in named: members[canon[p]].append(x)
label = {}
for x, p in named: label.setdefault(canon[p], bn.cache[str(x["id"])]["complex_name"])

def stats(listings):
    r = [x["ratio"] for x in listings if x["ratio"]]
    m = st.median(r) if r else None
    return {"n": len(listings), "level": m, "spread": st.median(abs(a / m - 1) for a in r) if r else None,
            "premium": sum(bool(PREMIUM.search(x.get("text") or "")) for x in listings) / len(listings) if listings else 0}

def subject_complex(k):
    info = bn.cache.get(str(bt.A[k]["id"])) or {}
    if not info.get("complex_name"): return None
    p = primary(info)
    if not p: return None
    if p in canon: return canon[p]
    return next((r for r in roots if min(len(p), len(r)) >= 6 and same_name(r, p)), None)  # a spelling the crawl lacks

import os
SUBJECT_MIN_N = int(os.environ.get("SUBJECT_MIN_N", 3))   # other listings the flat's own complex needs for its class
def is_premium(s, rule, min_n=3):
    if not s or s["n"] < min_n or s["level"] is None: return False
    kind, t = rule
    if kind == "level": return s["level"] >= t
    if kind == "words": return s["premium"] >= t
    if kind == "both": return s["level"] >= t[0] and s["premium"] >= t[1]
    if kind == "any": return True   # every complex with 3+ listings, cheap ones too

# 3. Per test flat: current estimate (neighbourhood x street), and the premium-pool estimate
R = bt.R
data = {}
for k, r in R.items():
    subj, _ = bt.building(k)
    i = r["inputs"]; mult = i["area"] * APPRAISAL_FACTOR * (BANK_FIRST_FLOOR if i["floor"] == 1 else 1)
    base = st.median(c["adjusted_usd_m2"] for c in r["comparable_list"] if not c.get("outlier"))
    lv = streets.street_level(subj.urban_id, subj.street_id, subj)
    cur = base * (lv["factor"] if lv else 1)
    # its own listings and look-alikes (a repost is the same size: same text, or the same price)
    texts = [_plain(o.get("comment"))[:600] for o in subj.own_listings]; prices = [usd(o)[0] for o in subj.own_listings if usd(o)[0]]
    def lookalike(x):
        if abs((x["area"] or 0) - subj.area) > max(3, subj.area * 0.05): return False
        if any(abs(x["usd"] / p - 1) <= 0.03 for p in prices): return True
        t = _plain(x.get("text"))[:600]
        return bool(t) and any(m and SequenceMatcher(None, t, m).ratio() >= 0.5 for m in texts)
    mine = {x["id"] for x, _ in named if x["id"] in subj.exclude_ids or lookalike(x)}
    cx = subject_complex(k)
    own = stats([x for x in members.get(cx, []) if x["id"] not in mine]) if cx else None
    data[k] = dict(subj=subj, mult=mult, bank=r["bank_usd"], cur=cur, base=base, cx=cx, own=own, mine=mine,
                   street=lv["level"] if lv else 1.0)

GLOBAL = {c: stats(ls) for c, ls in members.items()}
PREM = {}
def premium_complexes(k, rule):
    if (k, rule) not in PREM:
        d = data[k]; touched = {complex_of[i] for i in d["mine"] if i in complex_of}
        PREM[(k, rule)] = [c for c in members if is_premium(stats([x for x in members[c] if x["id"] not in d["mine"]])
                                                            if c in touched else GLOBAL[c], rule)]
    return PREM[(k, rule)]

def pool_level(k, rule, wide=False):
    d = data[k]; subj = d["subj"]
    pool = [x for c in set(premium_complexes(k, rule)) | {d["cx"]} for x in members[c]
            if x["id"] not in d["mine"] and (wide or x["urban_id"] == subj.urban_id or c == d["cx"])]
    comps, _ = select(pool, subj)
    adj = [adjust(c, subj) for c in comps]
    if len(adj) < 3: return None, 0
    m = st.median(adj); used = [a for a in adj if abs(a / m - 1) <= OUTLIER]
    return st.median(used), len(used)

def err(L, d): return (round(L * d["mult"], -3) / d["bank"] - 1) * 100

AGREE = 0.08   # its listings within about ±8% of each other: count them fully, else as half
def option(rule, how, k_blend=None, w=1.0, s=3):
    out = {}
    for k, d in data.items():
        L = d["cur"]
        if d["cx"] and is_premium(d["own"], rule, SUBJECT_MIN_N):
            if how == "complex + street":   # the complex's listings blended with nearby buildings (its street)
                o = d["own"]; n_eff = o["n"] if o["spread"] <= AGREE else o["n"] / 2
                lvl = (n_eff * o["level"] + s * d["street"]) / (n_eff + s)
                L = d["base"] * lvl ** w
            elif how == "complex factor":     # its own complex's level, shrunk, in place of the street factor
                lvl = (d["own"]["n"] * d["own"]["level"] + s) / (d["own"]["n"] + s)
                L = d["base"] * lvl ** w
            else:
                P, n = pool_level(k, rule, wide=(how == "premium pool, city"))
                if P: L = P if k_blend is None else (n * P + k_blend * d["cur"]) / (n + k_blend)
        out[k] = err(L, d)
    return out

if __name__ == "__main__":
    print(f"{bt.RUN}: {len(members):,} complexes named in {len(named):,} new-building listings; "
          f"{sum(len(v) >= 3 for v in members.values())} with 3+ listings")
    flats = [k for k in data if data[k]["cx"]]
    print(f"test flats whose complex is in the directory: {len(flats)}")
    if "--groups" in RUN_ARGS:
        import collections
        for c in sorted({data[k]["cx"] for k in flats}):
            print(f"   {label[c]}: {collections.Counter(bn.cache[str(x['id'])]['complex_name'] for x in members[c]).most_common(8)}")
    for k in sorted(flats):
        d = data[k]; o = d["own"]
        print(f"   {k} {str(R[k]['neighbourhood']):<18} {label[d['cx']]:<24} {o['n']:3} listings  level {o['level'] or 0:4.2f}  "
              f"premium words {o['premium']:4.0%}  now {err(d['cur'], d):+6.1f}%")
    # Do banks follow a complex's asking level? Bank against the neighbourhood-only estimate (no street factor),
    # against the complex's level: slope 1 = banks follow it fully, 0 = they ignore it.
    import math
    pts = [(math.log(d["own"]["level"]), math.log(d["bank"] / (d["base"] * d["mult"])), k) for k, d in data.items()
           if d["own"] and d["own"]["n"] >= 3 and d["own"]["level"]]
    if len(pts) >= 3:
        mx = st.mean(p[0] for p in pts); my = st.mean(p[1] for p in pts)
        slope = sum((x - mx) * (y - my) for x, y, _ in pts) / sum((x - mx) ** 2 for x, _, _ in pts)
        print(f"\nflats whose complex has 3+ other listings: {len(pts)}; bank vs neighbourhood level follows the complex's "
              f"level with slope {slope:.2f} (1 = fully)")
        for x, y, k in sorted(pts):
            print(f"   {k} {label[data[k]['cx']]:<24} complex asks {math.exp(x) - 1:+5.0%} vs its neighbourhood; "
                  f"bank is {math.exp(y) - 1:+5.0%} vs the neighbourhood estimate")
    current = {k: err(d["cur"], d) for k, d in data.items()}
    first = [k for k in data if int(k[4:]) <= 74]; rest = [k for k in data if int(k[4:]) > 74]
    def line(name, e):
        changed = [k for k in e if abs(e[k] - current[k]) > 0.05]
        sub = (f"mean |error| {st.mean(abs(current[k]) for k in changed):4.1f}% -> {st.mean(abs(e[k]) for k in changed):4.1f}%, "
               f"better {sum(abs(e[k]) < abs(current[k]) for k in changed)}, worse {sum(abs(e[k]) > abs(current[k]) for k in changed)}") if changed else "-"
        print(f"{name:<44} all: {bt.score(list(e.values()))} | changed {len(changed):2}: {sub}")
    line("current (neighbourhood x street)", current)
    for rule in [("level", 1.10), ("level", 1.15), ("level", 1.20), ("words", 0.5), ("both", (1.10, 0.5))]:
        for how, kb in [("premium pool", None), ("premium pool", 4), ("premium pool, city", None)]:
            line(f"{rule[0]} {rule[1]} · {how}{'' if kb is None else ' blend k=' + str(kb)}", option(rule, how, kb))
        for w in (0.5, 0.75, 1.0):
            line(f"{rule[0]} {rule[1]} · complex factor w={w}", option(rule, "complex factor", w=w))
    for w in (0.3, 0.5, 0.7, 1.0):
        for sh in (3, 8):
            line(f"every complex · complex factor w={w} s={sh}", option(("any", 0), "complex factor", w=w, s=sh))
    print("\ncomplex blended with its street (nearby buildings), listings that disagree count half:")
    for rule in [("any", 0), ("level", 1.15)]:
        for w in (0.5, 0.75, 1.0):
            for sh in (5,):
                line(f"{'every complex' if rule[0] == 'any' else 'complex 15%+ above'} · w={w} street weight {sh}", option(rule, "complex + street", w=w, s=sh))
    blend = option(("any", 0), "complex + street", w=0.75, s=5)
    print("\nper flat, every complex blended with its street, w=0.75:")
    for k in sorted(flats):
        o = data[k]["own"]
        if abs(blend[k] - current[k]) > 0.05:
            print(f"   {k} {label[data[k]['cx']]:<24} {o['n']:3} listings, spread ±{o['spread'] or 0:4.0%}, level {o['level'] or 0:4.2f}, street {data[k]['street']:4.2f}: now {current[k]:+6.1f}% -> {blend[k]:+6.1f}%")
    pool = option(("level", 1.15), "premium pool"); fac = option(("level", 1.15), "complex factor", w=0.75)
    print("\nper flat, complex asking 15%+ above its neighbourhood: premium complexes nearby / own complex's level x0.75:")
    for k in sorted(flats):
        if abs(pool[k] - current[k]) > 0.05 or abs(fac[k] - current[k]) > 0.05:
            print(f"   {k} {label[data[k]['cx']]:<24} now {current[k]:+6.1f}% -> premium pool {pool[k]:+6.1f}% "
                  f"({pool_level(k, ('level', 1.15))[1]} comparables), complex factor {fac[k]:+6.1f}%")

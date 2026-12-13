# Are a street's prices predicted by the streets around it (OSM geometry, by name)? And the premium test flats' surroundings.
import json, math, statistics as st, collections, sys
sys.path.insert(0, "/Users/macbook/Desktop/apartment-estimator/src")
from apartment_estimator.myhome import URBAN_IDS
INV = {v: k for k, v in URBAN_IDS.items()}
placed = {k: [tuple(p) for p in v] for k, v in json.load(open("/Users/macbook/Desktop/apartment-estimator/data/osm_placed.json")).items()}
T = json.load(open("/Users/macbook/Desktop/apartment-estimator/data/street_levels.json"))
table, names = T["streets"], T["names"]
label = {}
for k, sid in names.items():
    u, n = k.split("|", 1); label.setdefault(f"{u}:{sid}", n)
def km(a, b): return math.hypot((a[0] - b[0]) * 111.0, (a[1] - b[1]) * 83.0)
def dist(a, b): return min(km(p, q) for p in placed[a][:60] for q in placed[b][:60])
keys = [k for k in placed if k in table]
# a quick spatial grid so each street is compared with streets near it only
grid = collections.defaultdict(set)
for k in keys:
    for p in placed[k]: grid[(int(p[0] / 0.01), int(p[1] / 0.01))].add(k)
def near(k, r):
    cand = set()
    for p in placed[k]:
        gx, gy = int(p[0] / 0.01), int(p[1] / 0.01)
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1): cand |= grid[(gx + dx, gy + dy)]
    cand.discard(k)
    return [c for c in cand if dist(k, c) <= r]
def level(rows): return st.median(r[4] for r in rows)
print("Does the area around a street predict its prices? Streets with 10+ listings; their level vs:")
for r in (0.3, 0.5, 0.8):
    e_nb, e_one, n = [], [], 0
    for k in keys:
        if len(table[k]) < 10: continue
        nb = [row for c in near(k, r) for row in table[c]]
        if len(nb) < 10: continue
        own = level(table[k]); e_nb.append(abs(level(nb) / own - 1)); e_one.append(abs(1 / own - 1)); n += 1
    print(f"   streets within {r} km ({n} streets): typical gap {st.median(e_nb):5.1%} | neighbourhood average: {st.median(e_one):5.1%}")
for u, sid, what in [(70, None, ""), ]: pass

# Streets that are clearly dearer or cheaper than their neighbourhood: does the area around them say so too?
xs, ys = [], []
for k in keys:
    if len(table[k]) < 10: continue
    nb = [row for c in near(k, 0.5) for row in table[c]]
    if len(nb) < 10: continue
    xs.append(math.log(level(table[k]))); ys.append(math.log(level(nb)))
mx, my = st.mean(xs), st.mean(ys)
slope = sum((x - mx) * (y - my) for x, y in zip(xs, ys)) / sum((x - mx) ** 2 for x in xs)
corr = sum((x - mx) * (y - my) for x, y in zip(xs, ys)) / math.sqrt(sum((x - mx) ** 2 for x in xs) * sum((y - my) ** 2 for y in ys))
print(f"\nstreet level vs the area within 0.5 km: correlation {corr:+.2f}, slope {slope:+.2f}")
for lo, hi, name in [(-9, -0.10, "10%+ cheaper"), (-0.10, 0.10, "within ±10%"), (0.10, 9, "10%+ dearer")]:
    sel = [(x, y) for x, y in zip(xs, ys) if lo <= x < hi]
    if sel: print(f"   streets {name:<13} ({len(sel):3}): street {math.exp(st.median(x for x, _ in sel)) - 1:+5.0%}, area around it {math.exp(st.median(y for _, y in sel)) - 1:+5.0%}")
print("\nsanity: Vake streets and what is within 0.5 km")
for k in [k for k in keys if k.startswith("38:") and len(table[k]) >= 25][:6]:
    nb = sorted(near(k, 0.5), key=lambda c: -len(table[c]))[:6]
    print(f"   {label.get(k)} ({len(table[k])} listings, level {level(table[k]):.2f}) -> {[label.get(c) for c in nb]}")

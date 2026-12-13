# OpenStreetMap streets (data/osm_streets.json: Overpass, named highways in a Tbilisi box, 11 Dec 2026, ODbL) matched
# to our street IDs by name only, never by listing pins; same-name streets resolved by the first-name initial and the
# neighbourhood middle (from its uniquely matched streets). Writes data/osm_placed.json.
# Match our street names (myhome addresses, per neighbourhood) to OpenStreetMap streets by name only (no pins).
import json, math, re, collections, sys
sys.path.insert(0, "/Users/macbook/Desktop/apartment-estimator/src")
from apartment_estimator.myhome import URBAN_IDS
INV = {v: k for k, v in URBAN_IDS.items()}
osm = json.load(open("/Users/macbook/Desktop/apartment-estimator/data/osm_streets.json"))["elements"]
TYPE = {"ქუჩა", "ქ", "გამზირი", "გამზ", "შესახვევი", "შეს", "ჩიხი", "მოედანი", "ხეივანი", "აღმართი", "დაღმართი", "გზატკეცილი",
        "ტუპიკი", "კვარტალი", "მიკრორაიონი", "მ", "რ", "street", "st", "str", "avenue", "ave", "lane", "blind", "alley", "square",
        "highway", "road", "turn", "deadend", "dead", "end", "ascent", "descent", "embankment", "სანაპირო", "გზა", "ulitsa", "улица", "проспект", "переулок", "тупик"}
LAT = str.maketrans({"ა":"a","ბ":"b","გ":"g","დ":"d","ე":"e","ვ":"v","ზ":"z","თ":"t","ი":"i","კ":"k","ლ":"l","მ":"m","ნ":"n","ო":"o","პ":"p","ჟ":"zh","რ":"r","ს":"s","ტ":"t","უ":"u","ფ":"p","ქ":"k","ღ":"gh","ყ":"q","შ":"sh","ჩ":"ch","ც":"ts","ძ":"dz","წ":"ts","ჭ":"ch","ხ":"kh","ჯ":"j","ჰ":"h"})
def latin(w): return w.translate(LAT).replace("kh", "h").replace("gh", "g").replace("q", "k").replace("y", "i")
def stem(w):
    w = latin(w.lower())
    for suf in ("is", "s", "i"):
        if w.endswith(suf) and len(w) - len(suf) >= 4: w = w[:-len(suf)]; break
    return w
def key(name):
    words = [w for w in re.sub(r"[\d#№.,;:()/\-\"'«»„“]+", " ", (name or "").lower()).split() if w not in TYPE]
    words = [w for w in words if len(w) >= 4]
    return stem(max(words, key=len)) if words else None
# OSM: key -> list of segment centres
segs = collections.defaultdict(list)
for e in osm:
    t = e["tags"]; c = e.get("center")
    if not c: continue
    ks = {key(t.get(f)) for f in ("name", "name:ka", "name:en", "name:ru", "alt_name", "alt_name:en", "old_name")} - {None}
    for k in ks: segs[k].append((c["lat"], c["lon"]))
def km(a, b): return math.hypot((a[0] - b[0]) * 111.0, (a[1] - b[1]) * 111.0 * math.cos(math.radians(41.7)))
def clusters(pts, gap=1.0):   # streets of one name far apart: separate streets
    out = []
    for p in pts:
        for c in out:
            if any(km(p, q) <= gap for q in c): c.append(p); break
        else: out.append([p])
    return out
names = json.load(open("/Users/macbook/Desktop/apartment-estimator/data/street_levels.json"))
table = names["streets"]; nm = names["names"]
listings = {k: len(v) for k, v in table.items()}
sid_names = collections.defaultdict(set)
for k, sid in nm.items():
    u, n = k.split("|", 1); sid_names[(int(u), sid)].add(n)
found = unique = 0; total_l = found_l = 0; amb = []
for (u, sid), ns in sid_names.items():
    n_l = listings.get(f"{u}:{sid}", 0); total_l += n_l
    ks = {key(n) for n in ns} - {None}
    cands = [c for k in ks for c in clusters(segs.get(k, []))]
    if cands:
        found += 1; found_l += n_l
        if len(cands) == 1: unique += 1
        else: amb.append((INV.get(u), sorted(ns)[:2], len(cands)))
print(f"OSM: {len(osm):,} named street segments, {len(segs):,} street names")
print(f"our streets (neighbourhood x street ID): {len(sid_names):,}; found in OSM: {found:,} ({found/len(sid_names):.0%}), "
      f"holding {found_l/total_l:.0%} of listings; one place only: {unique:,}; same name in 2+ places: {len(amb):,}")
for a in amb[:12]: print("   ambiguous:", a)

# Resolve: (1) the first-name initial our names carry ("დადიანი ც" = Tsotne Dadiani), (2) the neighbourhood's
# middle, from its streets that matched one place only (street names, not pins); pick the nearest place.
segs_named = collections.defaultdict(list)   # key -> [(centre, full osm names)]
for e in osm:
    t = e["tags"]; c = e.get("center")
    if not c: continue
    full = " ".join(str(t.get(f) or "") for f in ("name", "name:ka", "name:en", "name:ru")).lower()
    for k in {key(t.get(f)) for f in ("name", "name:ka", "name:en", "name:ru", "alt_name", "alt_name:en", "old_name")} - {None}:
        segs_named[k].append(((c["lat"], c["lon"]), full))
def initials(n):
    return {latin(w)[0] for w in re.sub(r"[\d#№.,;:()/\-]+", " ", n.lower()).split() if 1 <= len(w) <= 3 and w not in TYPE}
place = {}
for (u, sid), ns in sid_names.items():
    ks = {key(n) for n in ns} - {None}
    cs = []
    for k in ks:
        for cl in clusters([p for p, _ in segs_named.get(k, [])]):
            fulls = " ".join(f for p, f in segs_named[k] if p in cl)
            cs.append((cl, fulls))
    ini = set().union(*(initials(n) for n in ns)) if ns else set()
    if len(cs) > 1 and ini:
        keep = [(cl, f) for cl, f in cs if any(latin(w)[0] in ini for w in f.split() if len(w) >= 3 and key(w) not in ks)]
        if keep: cs = keep
    place[(u, sid)] = cs
mid = {}
for u in {u for u, _ in place}:
    pts = [p for (uu, _), cs in place.items() if uu == u and len(cs) == 1 for p in cs[0][0]]
    if pts: mid[u] = (sum(p[0] for p in pts) / len(pts), sum(p[1] for p in pts) / len(pts))
resolved = {}
for (u, sid), cs in place.items():
    if not cs: continue
    if len(cs) == 1: resolved[(u, sid)] = cs[0][0]; continue
    if u in mid:
        best = min(cs, key=lambda c: min(km(p, mid[u]) for p in c[0]))
        if min(km(p, mid[u]) for p in best[0]) <= 3.0: resolved[(u, sid)] = best[0]
rl = sum(listings.get(f"{u}:{s}", 0) for u, s in resolved)
print(f"placed after initials + neighbourhood middle: {len(resolved):,} of {len(sid_names):,} streets ({len(resolved)/len(sid_names):.0%}), "
      f"{rl/total_l:.0%} of listings")
json.dump({f"{u}:{s}": pts for (u, s), pts in resolved.items()}, open("/Users/macbook/Desktop/apartment-estimator/data/osm_placed.json", "w"))

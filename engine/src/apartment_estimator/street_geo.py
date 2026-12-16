"""Where our streets are, from the map, by NAME (never by listing pins, which are mostly wrong).

Each street of the street table (streets.py) is matched to OpenStreetMap ways (data/osm_streets.json, Overpass,
ODbL) by surname, initials, numerals and kind (street / lane / slope); bridges, squares, parks and tunnels never.
Georgian map names come first: an English "Ilia Chavchavadze 1st Dead End" passed for Chavchavadze Avenue.
One name found in several places of the city (pieces within PIECE_GAP_KM chain into one place) is placed in the one
nearest the middle of its neighbourhood (the middle of the streets that matched only one place).

Built 16 Dec 2026 after three faults of the first placement (osm_placed.json): "Mindeli" on the Mindeli bridge
(9 km off), "Kavtaradze" on Liziko Kavtaradze St in Vake, and Tsinamdzghvrishvili "13 km long" (same-name streets
merged). Points are the centres of a street's map pieces, so distances are good to a few hundred metres.

    build()            -> writes data/street_geo.json  ("urban:street_id" -> {"osm": name, "points": [[lat, lon]]})
    near(key, km)      -> the street and the streets whose middle is within km of it
"""
from collections import defaultdict
from functools import lru_cache
import json
import math
from pathlib import Path
import statistics as st

from apartment_estimator import streets

DATA = Path(__file__).resolve().parents[2] / "data"
OSM = DATA / "osm_streets.json"
GEO = DATA / "street_geo.json"
PIECE_GAP_KM = 0.6     # map pieces of one name closer than this are one street
MAX_FROM_MIDDLE_KM = 6  # a street of a neighbourhood lies within this of the neighbourhood's middle
NOT_STREETS = ("ხიდი", "bridge", "მოედანი", "square", "გვირაბი", "tunnel", "პარკი", "park", "ბაღი", "garden")
KIND_WORDS = ("ქუჩა", "გამზირი", "შესახვევი", "ჩიხი", "აღმართი", "დაღმართი", "კვარტალი", "მიკრორაიონი", "გზატკეცილი",
              "სანაპირო", "ხეივანი", "ტუპიკი", "street", "avenue", "lane", "dead end", "highway", "embankment",
              "quarter")


def km(a, b):
    return math.hypot((a[0] - b[0]) * 111.2, (a[1] - b[1]) * 111.2 * math.cos(math.radians(41.72)))


def _georgian(text):
    return any("ა" <= ch <= "ჰ" for ch in text)


def _ways(elements):
    out = []
    for e in elements:
        t, c = e.get("tags") or {}, e.get("center")
        ka = [t[k] for k in ("name:ka", "name", "old_name", "alt_name") if t.get(k) and _georgian(t[k])]
        names = ka or [t[k] for k in ("name:en", "name") if t.get(k)]
        text = " ".join(names).lower()
        if not c or not names or any(w in text for w in NOT_STREETS) or not any(w in text for w in KIND_WORDS):
            continue
        out.append((t.get("name:ka") or t.get("name"), [streets._parts(n) for n in names], (c["lat"], c["lon"])))
    return out


def _fits(ours, theirs, known=frozenset()):
    """Our name (its parts) fits one of the map way's names."""
    s1, n1, i1, k1, _ = ours
    i1 = i1 or known  # a name written without its initial keeps the street's initial from its other names
    i_all = frozenset().union(*(t[2] for t in theirs))  # the same for the map's names
    for s2, n2, i2, k2, main2 in theirs:
        i2 = i2 or i_all
        if (s1 and any(streets._same_surname(s1[0], b) for b in main2) and n1 == n2 and k1 == k2
                and not (i1 and i2 and not i1 & i2)):
            return True
    return False


def _places(points):
    """One name's map pieces split into places: pieces closer than PIECE_GAP_KM chain together."""
    left, out = list(points), []
    while left:
        grp, i = [left.pop()], 0
        while i < len(grp):
            close = [q for q in left if km(q, grp[i]) <= PIECE_GAP_KM]
            left = [q for q in left if q not in close]
            grp += close
            i += 1
        out.append(grp)
    return out


def build(elements=None, names_by_street=None):
    """{"urban:street_id": {"osm", "points"}} for every street of the table the map has; written to GEO when
    elements is None (read from OSM)."""
    write = elements is None
    elements = json.loads(OSM.read_text())["elements"] if elements is None else elements
    names_by_street = streets._names_by_street() if names_by_street is None else names_by_street
    ways = _ways(elements)
    groups = {}
    for (u, sid), names in names_by_street.items():
        parts = [streets._parts(n) for n in names]
        known = frozenset().union(*(p[2] for p in parts))
        by_name = defaultdict(list)
        for name, theirs, c in ways:
            if any(_fits(p, theirs, known) for p in parts):
                by_name[name].append(c)
        places = [(name, grp) for name, pts in by_name.items() for grp in _places(pts)]
        if places:
            groups[(u, sid)] = places
    middle = {}
    for u in {u for u, _ in groups}:
        one = [p for (uu, _), g in groups.items() if uu == u and len(g) == 1 for p in g[0][1]]
        if len(one) >= 5:
            middle[u] = (st.median(p[0] for p in one), st.median(p[1] for p in one))
    out = {}
    for (u, sid), places in groups.items():
        if u not in middle:
            continue
        name, pts = min(places, key=lambda np: min(km(p, middle[u]) for p in np[1]))
        if min(km(p, middle[u]) for p in pts) <= MAX_FROM_MIDDLE_KM:
            out[f"{u}:{sid}"] = {"osm": name, "points": [list(p) for p in pts]}
    if write:
        GEO.write_text(json.dumps(out, ensure_ascii=False))
        table.cache_clear()
    return out


@lru_cache(maxsize=1)
def table():
    return json.loads(GEO.read_text()) if GEO.exists() else {}


def _middle(points):
    n = len(points) // 2
    return (sorted(p[0] for p in points)[n], sorted(p[1] for p in points)[n])


def near(key, radius_km, geo=None):
    """The street `key` ("urban:street_id") and every placed street whose MIDDLE is within radius_km of the nearest
    point of it (a long avenue counts only when its middle is near: Chavchavadze's ads run for kilometres).
    radius 0, or a street not on the map: the street alone."""
    geo = table() if geo is None else geo
    if not radius_km or key not in geo:
        return {key}
    own = geo[key]["points"]
    return {k for k, v in geo.items() if k == key or min(km(a, _middle(v["points"])) for a in own) <= radius_km}

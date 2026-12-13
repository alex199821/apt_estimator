"""How much a street asks above or below the rest of its neighbourhood.

Two streets of one neighbourhood can differ by 20% or more (Abashidze against Kipshidze in Vake), and the
neighbourhood's comparables only give its average. Each listing's asking $/m2 is divided by the median of its
neighbourhood for the same building type, condition and size band (and by its floor's factor); a street's level
is the median of its listings, shrunk toward 1 when it has few (STREET_SHRINK pseudo-listings at 1.0). The
neighbourhood level is then multiplied by level ** STREET_WEIGHT.

The street comes from the address (map pins are mostly wrong; the street is right). The table is built from a
full crawl by scripts/street_levels.py into data/street_levels.json. The subject's own listings, and anything
on its street that looks like a repost of it (same floor and floors, about the same m2), never count toward its
street's level: in the blind test those would carry the flat's own asking price.
"""
from collections import defaultdict
from functools import lru_cache
import json
from pathlib import Path
import re
import statistics as st

TABLE = Path(__file__).resolve().parents[2] / "data" / "street_levels.json"
STREET_SHRINK = 5     # pseudo-listings at the neighbourhood level: a street with 5 listings moves halfway
STREET_WEIGHT = 0.5   # share of the street's gap that is applied (see the fit in scripts/street_levels.py)
REPOST_AREA = 3       # m2: a listing this close in size on the same floor of the same street may be the subject
STATED_MIN = 5        # listings a street named in a description needs before the flat is moved onto it
PEERS = False         # shrink a thin street toward its same-class neighbours (street_peers), not its neighbourhood
PEER_BELOW = 20       # ... when it has fewer listings than this

# Street names compared by surname: words that only say what kind of street it is are left out, Georgian is
# transliterated and the genitive ending dropped ("ვ. გოძიაშვილის ქ." and "Vaso Godziashvili Street" meet)
TYPE_WORDS = {"ქუჩა", "ქუჩაზე", "ქ", "გამზირი", "გამზირზე", "გამზ", "შესახვევი", "შეს", "ჩიხი", "მოედანი", "ხეივანი",
              "აღმართი", "დაღმართი", "გზატკეცილი", "ტუპიკი", "კვარტალი", "მიკრორაიონი", "სანაპირო", "გზა", "street",
              "st", "str", "avenue", "ave", "lane", "blind", "alley", "square", "highway", "road", "turn", "deadend",
              "dead", "end", "ascent", "descent", "embankment", "ulitsa", "улица", "проспект", "переулок", "тупик"}
_LAT = str.maketrans({"ა": "a", "ბ": "b", "გ": "g", "დ": "d", "ე": "e", "ვ": "v", "ზ": "z", "თ": "t", "ი": "i",
                      "კ": "k", "ლ": "l", "მ": "m", "ნ": "n", "ო": "o", "პ": "p", "ჟ": "zh", "რ": "r", "ს": "s",
                      "ტ": "t", "უ": "u", "ფ": "p", "ქ": "k", "ღ": "gh", "ყ": "q", "შ": "sh", "ჩ": "ch", "ც": "ts",
                      "ძ": "dz", "წ": "ts", "ჭ": "ch", "ხ": "kh", "ჯ": "j", "ჰ": "h"})


@lru_cache(maxsize=1)
def table():
    return json.loads(TABLE.read_text()) if TABLE.exists() else {"streets": {}, "names": {}, "districts": {}}


def normalise(address):
    from apartment_estimator.estimate import _street
    return _street(address)


def street_id_for(urban_id, address):
    """The street ID of an address in a neighbourhood, from the names seen in the crawl; None if unknown."""
    name = normalise(address)
    return table()["names"].get(f"{urban_id}|{name}") if name and urban_id else None


def _stem(word):
    w = word.lower().translate(_LAT).replace("kh", "h").replace("gh", "g").replace("q", "k").replace("y", "i")
    for suffix in ("is", "s", "i"):
        if w.endswith(suffix) and len(w) - len(suffix) >= 4:
            return w[:-len(suffix)]
    return w


def _words(name):
    words = re.sub(r"[\d#№.,;:()/\-\"'«»„“]+", " ", (name or "").lower()).split()
    return [w for w in words if w not in TYPE_WORDS and len(w) >= 4]


def street_keys(name):
    """Every word of a street name that could be its surname, stemmed."""
    return {_stem(w) for w in _words(name)}


@lru_cache(maxsize=1)
def _by_key():
    """surname -> {(urban_id, street_id)} for every street name in the table (its longest word)."""
    out = defaultdict(set)
    for k, sid in table()["names"].items():
        u, name = k.split("|", 1)
        words = _words(name)
        if words:
            out[_stem(max(words, key=len))].add((int(u), sid))
    return out


def _listings(urban_id, street_id):
    return len(table()["streets"].get(f"{urban_id}:{street_id}", []))


def stated_street(urban_id, street_id, address, stated, min_listings=STATED_MIN):
    """(urban_id, street_id) of the street a description says the building is on, when it is not the listed one.

    Agents post flats under a better-known street or neighbourhood nearby (apt_106: listed on Gelovani in
    Saburtalo; the text says Vaso Godziashvili Street, which myhome files under Vashlijvari). The named street
    is looked for in the flat's neighbourhood first, then in the other neighbourhoods of its district; it needs
    min_listings listings to be trusted. None when the text names the listed street, or nothing is found."""
    keys = street_keys(stated)
    if not keys or not urban_id:
        return None
    listed = street_keys(address) | {key for key, places in _by_key().items() if (urban_id, street_id) in places}
    if keys & listed:
        return None
    found = {p for k in keys for p in _by_key().get(k, ()) if _listings(*p) >= min_listings}
    district = table().get("districts", {})
    here = [p for p in found if p[0] == urban_id]
    near = [p for p in found if district.get(str(p[0])) and district.get(str(p[0])) == district.get(str(urban_id))]
    pick = here or near
    return max(pick, key=lambda p: _listings(*p)) if pick else None


def _clean(rows, subject):
    """Leave out the subject's own listings and look-alikes (see the module notes)."""
    if subject is None:
        return rows
    own = set(subject.exclude_ids)
    return [r for r in rows if r[0] not in own and not (
        r[2] == subject.floor and r[3] == subject.total_floors and abs((r[1] or 0) - subject.area) <= REPOST_AREA)]


def street_level(urban_id, street_id, subject=None, shrink=STREET_SHRINK, weight=STREET_WEIGHT, peers=None,
                 peer_below=None):
    """{"factor", "level", "raw", "listings", "peers"} for a street, or None when nothing is known of it.
    subject: leave out its own listings and look-alikes (see the module notes).

    A street with fewer than peer_below listings is shrunk toward its same-class neighbour streets (picked by
    street_peers, read from its cache) instead of toward its whole neighbourhood; with no listings of its own it
    takes their level. "peers" then says which streets and how many of their listings."""
    peers = PEERS if peers is None else peers
    peer_below = PEER_BELOW if peer_below is None else peer_below
    if not (urban_id and street_id):
        return None
    rows = _clean(table()["streets"].get(f"{urban_id}:{street_id}") or [], subject)
    prior, peer_info = 1.0, None
    if peers and len(rows) < peer_below:
        from apartment_estimator import street_peers
        judged = street_peers.peers(urban_id, street_id)
        if judged and judged.get("peers"):
            prow = [r for p in judged["peers"]
                    for r in _clean(table()["streets"].get(f"{urban_id}:{p['street_id']}") or [], subject)]
            if prow:
                praw = st.median(r[4] for r in prow)
                prior = (len(prow) * praw + shrink) / (len(prow) + shrink)
                peer_info = {"streets": [p["name"] for p in judged["peers"]], "listings": len(prow),
                             "raw": round(praw, 4), "level": round(prior, 4)}
    if not rows and peer_info is None:
        return None
    raw = st.median(r[4] for r in rows) if rows else prior
    level = (len(rows) * raw + shrink * prior) / (len(rows) + shrink)
    return {"factor": round(level ** weight, 4), "level": round(level, 4), "raw": round(raw, 4), "listings": len(rows),
            "peers": peer_info}

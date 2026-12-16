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
    for suffix in ("is", "s", "i", "e"):  # "e": myhome's "ლორთქიფანიძე" meets ss.ge's "ლორთქიფანიძის"
        if w.endswith(suffix) and len(w) - len(suffix) >= 4:
            return w[:-len(suffix)]
    return w


def _listings(urban_id, street_id):
    return len(table()["streets"].get(f"{urban_id}:{street_id}", []))


def stated_street(urban_id, street_id, address, stated, min_listings=STATED_MIN):
    """(urban_id, street_id) of the street a description says the building is on, when it is not the listed one.

    Agents post flats under a better-known street or neighbourhood nearby (apt_106: listed on Gelovani in
    Saburtalo; the text says Vaso Godziashvili Street, which myhome files under Vashlijvari). The named street
    is looked for in the flat's neighbourhood first, then in the other neighbourhoods of its district; it needs
    min_listings listings to be trusted. None when the text names the listed street, or nothing is found.
    Matched by its surname, numbers and kind (_fits), never by any one word: "Zurab and Teimuraz Zaldastanishvili
    St" once matched King Teimuraz St in Didi Digomi, and every Gldani microdistrict matched "Gldani VII" (16 Dec 2026)."""
    if not stated or not urban_id:
        return None
    mine = _parts(stated)[0]
    listed = [_parts(n)[0] for n in [address, *_names_by_street().get((urban_id, street_id), [])] if n]
    if not mine or any(s and _same_surname(mine[0], s[0]) for s in listed):  # the listed street ("Nutsubidze" for
        return None                                                          # "Nutsubidze IV plateau")
    pick = best_street(stated, urban_id, min_listings)
    return None if not pick or pick[1] == street_id else pick


def _top_fits(name):
    """The streets a name fits best: (urban_id, score, listings, street_id, name), the highest score only."""
    fits = _fits(name)
    top = max((f[1] for f in fits), default=None)
    return [f for f in fits if f[1] == top]


def best_street(name, urban_id, min_listings=STATED_MIN, here_min=None):
    """(urban_id, street_id) of the street a written name means: in urban_id first (here_min listings, default
    min_listings), else in another neighbourhood of its district (min_listings); the best fit, then the most listings.
    By surname, numbers and kind (_fits), never by any one word. None when nothing fits."""
    here_min = min_listings if here_min is None else here_min
    district = table().get("districts", {})
    fits = _fits(name)
    here = [f for f in fits if f[0] == urban_id and f[2] >= here_min]
    near = [f for f in fits if f[0] != urban_id and f[2] >= min_listings and district.get(str(f[0]))
            and district.get(str(f[0])) == district.get(str(urban_id))]
    pick = here or near
    if not pick:
        return None
    f = max(pick, key=lambda f: (f[1], f[2]))
    return f[0], f[3]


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


# ss.ge writes a street differently from myhome: "ო.ლორთქიფანიძის ქ." against myhome's "ლორთქიფანიძე ო", "XI მიკრორაიონი,
# I კვარტალი - თემქა" against "თემქა xi მ რ i კვარტ". On 15 Dec 2026, 43 of the 74 learning flats (all from ss.ge) were
# priced with no street factor because only the exact myhome spelling was looked up. match() compares the parts instead:
# the surname (genitive dropped, nearly equal is enough: "წერეთლის" and "წერეთელი"), the initial (O. against M.
# Lortkipanidze), the quarter and microdistrict numbers, and lane against street.
_ROMAN = re.compile(r"^[ivx]+$")
LANE_WORDS = {"შესახვევი", "შესახვ", "შეს", "ჩიხი", "ჩიხ", "ტუპიკი", "lane", "blind", "deadend", "turn"}
SLOPE_WORDS = {"აღმართი", "დაღმართი", "აღმ", "დაღმ", "ascent", "descent", "rise", "ravine"}
NOT_NAMES = {"თბილისი", "საქართველო", "tbilisi", "georgia",  # a whole address in the street field
             "დასახლება", "დასახლების", "დას", "dasakhleba", "settlement"}  # "სამგორის დასახლება" is not any settlement
QUARTER_WORDS = {"კვარტალი", "კვარტ", "კვ", "მიკრორაიონი", "მიკრ", "პლატო", "პლ"}  # "ნუცუბიძის IV პლატო"
FORMER = re.compile(r"\(|\bყოფ|\bformer\b")  # "ცაგარელის ქ. (კრონშტატის)", "ცინცაძე ს ყოფ საბურთალოს": an old name after it
NOT_INITIALS = {"ძმ", "ქ"}  # "brothers", and "street"
NEAR_SURNAME = 0.85


@lru_cache(maxsize=None)
def _parts(name):
    """(surnames, quarter numbers, initials, kind) of a street name, ss.ge's or myhome's."""
    text = re.sub(r"(^|\s)მ\s*[/.]?\s*რ(\s|$|[.,])", r"\1 მიკრორაიონი \2", (name or "").lower())
    text = re.sub(r"\d+[^\s,]*", " ", text)  # house numbers with their letters: "20ა", "38ბკორპუსი"
    cut = FORMER.search(text)
    extra = re.sub(r"[\d#№.,;:()/\-\"'«»„“]+", " ", text[cut.start():]).split() if cut else []
    text = text[:cut.start()] if cut else text
    raw = re.sub(r"[\d#№.,;:()/\-\"'«»„“]+", " ", text).split()
    # A lone Latin i, v or x is an initial in a Latin name ("chavchavadze i": Ilia); in a Georgian one, or a quarter or
    # microdistrict, it is a number ("ნავთლუღის I ქ." is not "ნავთლუღის")
    quarter = bool(set(raw) & QUARTER_WORDS)
    georgian = bool(re.search(r"[ა-ჰ]", text))
    roman = {w for w in raw if _ROMAN.match(w) and (quarter or georgian or len(w) > 1)}
    numerals = frozenset(roman)
    words = [w for w in raw if w not in TYPE_WORDS | QUARTER_WORDS | LANE_WORDS | SLOPE_WORDS | NOT_NAMES
             and w not in roman and w not in NOT_INITIALS]
    main = max((w for w in words if len(w) >= 4), key=len, default=None)  # the surname
    surnames = [_stem(main)] + [_stem(w) for w in words + extra if len(w) >= 4 and w != main
                                and w not in TYPE_WORDS | NOT_NAMES and not w.startswith("ყოფ")] if main else []
    longest = frozenset(_stem(w) for w in words if main and len(w) == len(main))
    # The first letter of every other word: "ო." of "ო.ლორთქიფანიძის", "grigol" of "grigol chkhikvadze"
    # (full first names come before the surname; a word after it is a note such as "(ვაკე)")
    before = words[:words.index(main)] if main else []
    initials = {w.translate(_LAT)[0] for w in words if (w != main and len(w) <= 2) or (w in before and len(w) >= 4)}
    kind = ("lane" if set(raw) & LANE_WORDS else "slope" if set(raw) & SLOPE_WORDS else "street",
            quarter)  # a quarter or microdistrict meets only another
    return tuple(surnames), numerals, frozenset(initials), kind, longest


def _same_surname(a, b):
    from difflib import SequenceMatcher
    return a == b or (a[:3] == b[:3] and SequenceMatcher(None, a, b).ratio() >= NEAR_SURNAME) or (
        min(len(a), len(b)) >= 7 and a[:7] == b[:7])  # "კურსანტთა" and "კურსანტების"


@lru_cache(maxsize=1)
def _names_by_street():
    """(urban_id, street_id) -> its names in the table."""
    out = defaultdict(list)
    for k, sid in table()["names"].items():
        u, name = k.split("|", 1)
        out[(int(u), sid)].append(name)
    return out


def match(urban_id, address):
    """{"street_id", "how", "name", "candidates"} for an address in a neighbourhood: "exact" (myhome's spelling),
    "matched" (one street fits), "several" (more fit: the one sharing most surnames, then with most listings), or
    "none" (street_id None)."""
    if not (urban_id and address):
        return {"street_id": None, "how": "none", "name": None, "candidates": []}
    sid = street_id_for(urban_id, address)
    if sid:
        return {"street_id": sid, "how": "exact", "name": normalise(address), "candidates": [sid]}
    fits = [f for f in _fits(address) if f[0] == urban_id]
    if not fits:
        # An address without the street's numeral ("თეიმურაზის ქ." for "თეიმურაზ I"): the one street of that name in
        # the neighbourhood, whatever its numeral; none when there are more ("Gldani" fits every microdistrict).
        # 16 Dec 2026: new_129 on "თეიმურაზის ქ." in Didi Digomi had no street; "თეიმურაზ I" there has 207 listings.
        loose = {f[3]: f for f in _fits(address, any_numeral=True) if f[0] == urban_id}
        if len(loose) == 1:
            f = next(iter(loose.values()))
            return {"street_id": f[3], "how": "matched", "name": f[4], "candidates": [f[3]]}
        return {"street_id": None, "how": "none", "name": None, "candidates": []}
    fits = [f[1:] for f in fits]
    fits.sort(reverse=True)
    return {"street_id": fits[0][2], "how": "matched" if len(fits) == 1 else "several", "name": fits[0][3],
            "candidates": [(f[3], f[1]) for f in fits]}


def match_anywhere(address, min_listings=STATED_MIN, district_of=None):
    """[(urban_id, street_id, name, listings), ...]: every street the address fits, most listings first, in the
    district of neighbourhood district_of (any district when None); for a street ss.ge files under another
    neighbourhood than myhome does."""
    districts = table().get("districts", {})
    mine = districts.get(str(district_of)) if district_of else None
    fits = [f for f in _fits(address) if f[2] >= min_listings and (not mine or districts.get(str(f[0])) == mine)]
    return [(f[0], f[3], f[4], f[2]) for f in sorted(fits, key=lambda f: (f[1], f[2]), reverse=True)]


def _fits(address, any_numeral=False):
    """(urban_id, surnames shared, listings, street_id, name) of every street in the table the address fits.
    any_numeral: an address with no numeral also fits a street with one ("I", "VII")."""
    surnames, numerals, initials, kind, _ = _parts(address)
    fits = []
    for (u, sid), names in _names_by_street().items():
        best, which = (0, False), None
        for name in names:
            s2, n2, i2, k2, main2 = _parts(name)
            # the surname must be the other's surname (its longest word), not any word in it
            if (not surnames or not any(_same_surname(surnames[0], b) for b in main2)
                    or (n2 != numerals and not (any_numeral and not numerals)) or k2 != kind
                    or (initials and i2 and not initials & i2)):
                continue
            # the same word counts twice a nearly equal one ("ძმები კაკაბაძეების" before "კაკაბაძე პ")
            shared = sum(2 if a in s2 else 1 if any(_same_surname(a, b) for b in s2) else 0 for a in surnames)
            # then the same initials, when the address has some: "III ა მიკრორაიონი" is "iii ა მ რ", not "iii მ რ"
            score = (shared, bool(initials) and initials == i2)
            if score > best:
                best, which = score, name
        if which:
            fits.append((u, best, _listings(u, sid), sid, which))
    return fits


def find_street(urban_id, address):
    """The street ID of an address, written the myhome or the ss.ge way (match); None if no street fits."""
    return match(urban_id, address)["street_id"]


# The street decides the neighbourhood (the user, 16 Dec 2026): sellers and ss.ge file a flat under a neighbourhood
# that myhome, where the comparables come from, does not use for its street (apt_176: listed in Sop. Dighomi, on
# Vazha-Pshavela II lane, which myhome files under Saburtalo in every ad; apt_162: Grozny St, Chugureti on the ad,
# Kukia in every myhome ad). The flat is priced where myhome files its street, when that is clear, and only within
# the listed neighbourhood's district (a bad address match once pointed a Didube flat on Tsereteli Ave to Vake).
HOME_MIN = 5       # myhome ads the street needs in the neighbourhood it is moved to
HOME_SHARE = 0.8   # ... and the share of all the street's ads that neighbourhood holds
HOME_KEEP = 2      # the listed neighbourhood keeps the flat when it holds at least this many of the street's ads


@lru_cache(maxsize=1)
def _market_counts():
    """(urban_id, street_id) -> myhome ads in the full crawl (data/market_full.json.gz)."""
    from apartment_estimator.research import crawl
    out = defaultdict(int)
    for x in crawl():
        if x.get("urban_id") and x.get("street_id"):
            out[(int(x["urban_id"]), x["street_id"])] += 1
    return out


def street_home(urban_id, address, min_listings=HOME_MIN, share=HOME_SHARE, keep=HOME_KEEP):
    """(urban_id, street_id, name, ads there, all ads) of the neighbourhood myhome files the address's street under,
    when it is not the listed one, lies in the same district and holds most of the street's ads; None otherwise.
    The street is the one the address fits best (the most surnames shared; numerals and kind must agree, _fits)."""
    if not address or not urban_id:
        return None
    fits = _fits(address)
    if not fits:
        return None
    top = max(f[1] for f in fits)
    counts = _market_counts()
    fits = [(f[0], f[3], f[4], counts.get((f[0], f[3]), 0)) for f in fits if f[1] == top]
    total = sum(f[3] for f in fits)
    if not total or sum(f[3] for f in fits if f[0] == urban_id) >= keep:
        return None
    by_urban = defaultdict(int)
    for f in fits:
        by_urban[f[0]] += f[3]
    best = max(by_urban, key=by_urban.get)
    district = table().get("districts", {})
    if (best == urban_id or by_urban[best] < min_listings or by_urban[best] / total < share
            or not district.get(str(best)) or district.get(str(best)) != district.get(str(urban_id))):
        return None
    u, sid, name, _ = max((f for f in fits if f[0] == best), key=lambda f: f[3])
    return best, sid, name, by_urban[best], total

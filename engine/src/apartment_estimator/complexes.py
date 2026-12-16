"""How much a residential complex asks above its neighbourhood, for flats in premium complexes.

Some complexes ask far more than their neighbourhood for the same building type, condition and size (Lisi
Veranda +47% over Lisi lake, Retro Dadiani +44%, Axis Chavchavadze +32%), and banks follow about 3/4 of that
(11 Dec 2026, 13 test flats, slope 0.76). Most complexes that call themselves premium ask like their
neighbourhood (Monolith Green City, Bloom Bagebi, Filigreen), so the word alone is not used.

A complex's level is the median of its listings' asking $/m2 against their neighbourhood cell, as for streets
(see streets.py). With few listings it is uncertain (3 listings: typical miss 5%, 1 in 4 off by 10%+; 20
listings: 3%), so it is blended with its own street, which counts as COMPLEX_STREET_WEIGHT listings; listings
that disagree (median gap above COMPLEX_AGREE) count half. Nearby streets do not help: prices change street by
street (an OSM test, results in NEXT_STEPS.md). The factor, level ** COMPLEX_WEIGHT, replaces the street factor, and only
for complexes COMPLEX_PREMIUM or more above their neighbourhood: for ordinary and cheap complexes it did not
beat the street factor (a premium-complex test, results in NEXT_STEPS.md).

The directory comes from the full crawl, with complex names read by Gemini (scripts/building_names.py --crawl),
built by scripts/complex_directory.py into data/complexes.json. The subject's own listings and reposts of it
never count: in the blind test they would carry the flat's own asking price.
"""
from difflib import SequenceMatcher
from functools import lru_cache
import json
from pathlib import Path
import re
import statistics as st

TABLE = Path(__file__).resolve().parents[2] / "data" / "complexes.json"
COMPLEX_MIN_LISTINGS = 2     # other listings of the complex needed before it counts
COMPLEX_PREMIUM = 1.15       # applied only when the complex asks this much above its neighbourhood
COMPLEX_STREET_WEIGHT = 5    # its street counts as this many listings in the blend
COMPLEX_AGREE = 0.08         # listings within about ±8% of their median count fully, otherwise half
SAME_FLAT_PRICE = 0.03        # same m2, floor and building height at a price this close: one flat, posted again
COMPLEX_WEIGHT = 0.75        # share of the gap applied: banks follow about 3/4 of a complex's premium

LATIN = str.maketrans({"ა": "a", "ბ": "b", "გ": "g", "დ": "d", "ე": "e", "ვ": "v", "ზ": "z", "თ": "t", "ი": "i",
                       "კ": "k", "ლ": "l", "მ": "m", "ნ": "n", "ო": "o", "პ": "p", "ჟ": "zh", "რ": "r", "ს": "s",
                       "ტ": "t", "უ": "u", "ფ": "p", "ქ": "k", "ღ": "gh", "ყ": "q", "შ": "sh", "ჩ": "ch", "ც": "ts",
                       "ძ": "dz", "წ": "ts", "ჭ": "ch", "ხ": "kh", "ჯ": "j", "ჰ": "h"})
BLOCK = re.compile(r"(\s+(\d+|[a-zA-Zა-ჰ]|i{1,3}|iv|block\s*\w+|ბლოკი?\s*\w+|კორპუსი?\s*\w+))+$", re.I)


def norm(s):
    return re.sub(r"[^0-9a-zა-ჰа-я]+", "", (s or "").lower())


def spelling(name, developer=None, variants=()):
    """A complex name as one key: Latin letters (a Latin variant if there is one, else transliterated), block
    numbers dropped ("Filigreen 2" -> "filigreen"); None for a developer's name alone or a short name."""
    name = name or ""
    if not re.search(r"[A-Za-z]", name):
        name = next((v for v in variants if re.search(r"[A-Za-z]", v)), name)
    p = norm(BLOCK.sub("", name.strip()).lower().translate(LATIN))
    return p if len(p) >= 5 and p != norm((developer or "").lower().translate(LATIN)) else None


def same_name(p, q):
    """Spellings of one complex: Filigree / Filigreen / Filigrini, Monolith Green / Monolith Green City."""
    a, b = sorted((p, q), key=len)
    if len(a) < 6:
        return a == b
    prefix = next((i for i, (x, y) in enumerate(zip(a, b)) if x != y), len(a))
    return (SequenceMatcher(None, a, b).ratio() >= 0.88 or (prefix >= 6 and prefix >= 0.75 * len(a) and len(b) - len(a) <= 3)
            or (len(a) >= 8 and b.startswith(a)))


@lru_cache(maxsize=1)
def table():
    return json.loads(TABLE.read_text()) if TABLE.exists() else {"complexes": {}, "spellings": {}}


def find(name):
    """The directory key of a complex name, or None."""
    p = spelling(name)
    t = table()
    if not p or p in t.get("brands", []):  # "Archi" alone: a developer with many projects
        return None
    if p in t["spellings"]:
        return t["spellings"][p]
    return next((t["spellings"][q] for q in t["spellings"] if same_name(q, p)), None)


def find_on_street(name, urban_id, street_id):
    """The directory key of a complex the directory lists under another name: the one complex of the same developer
    (the name's first word, as "archi" in "Archi Central Park") with listings on the flat's own street. None when
    there is none or more than one (two Axis complexes on Tsintsadze St). 16 Dec 2026: new_003's "Archi Central Park"
    at Tamarashvili St 13 is listed as "Archi Tamarashvili"."""
    words = re.findall(r"\w+", (name or "").lower().translate(LATIN))
    brand = norm(words[0]) if words else ""
    if len(brand) < 3 or not (urban_id and street_id):
        return None
    keys = [k for k, c in table()["complexes"].items()
            if norm((c["name"] or "").lower().translate(LATIN)).startswith(brand)
            and any(r[1] == urban_id and r[2] == street_id for r in c["listings"])]
    return keys[0] if len(keys) == 1 else None


def _own(row, subject):
    """The subject's own listing, or a repost of it: the same size, and the same price or text."""
    from apartment_estimator.estimate import _plain  # the estimator imports this module
    lid, _, _, area, _, _, usd, _, text = row
    if lid in subject.exclude_ids:
        return True
    if abs((area or 0) - subject.area) > max(3, subject.area * 0.05):
        return False
    for o in subject.own_listings:
        price = ((o.get("price") or {}).get("2") or {}).get("price_total")
        if price and usd and abs(usd / price - 1) <= 0.03:
            return True
        mine = _plain(o.get("comment"))[:600]
        if mine and text and SequenceMatcher(None, text, mine).ratio() >= 0.5:
            return True
    return False


def _once(rows):
    """Each flat once: agents repost one flat under several street IDs (Kinor Vashlijvari's four listings were one
    designer flat, and gave apt_022 +8%; Retro Dadiani's two were one penthouse). 13 Dec 2026."""
    kept = []
    for r in rows:
        if not any(abs((r[3] or 0) - (k[3] or 0)) < 1 and r[4] == k[4] and r[5] == k[5] and r[6] and k[6]
                   and abs(r[6] / k[6] - 1) <= SAME_FLAT_PRICE for k in kept):
            kept.append(r)
    return kept


def complex_level(subject, street=None):
    """{"name", "listings", "raw", "spread", "level", "factor", "applied"} for the subject's complex, or None
    when it names none or the directory lacks it. street: streets.street_level() for the subject's street.
    "applied" is False when the complex has too few listings or asks like its neighbourhood: the street factor
    then stays."""
    name = getattr(subject, "complex_name", None)
    key = find(name) or find_on_street(name, getattr(subject, "urban_id", None), getattr(subject, "street_id", None))
    if not key:
        return None
    c = table()["complexes"][key]
    ratios = [r[7] for r in _once([r for r in c["listings"] if r[7] and not _own(r, subject)])]
    out = {"name": c["name"], "listings": len(ratios), "raw": None, "spread": None, "level": None, "factor": None,
           "applied": False}
    if len(ratios) < COMPLEX_MIN_LISTINGS:
        return out
    raw = st.median(ratios)
    spread = st.median(abs(r / raw - 1) for r in ratios)
    out.update(raw=round(raw, 4), spread=round(spread, 4))
    if raw < COMPLEX_PREMIUM:
        return out
    n = len(ratios) if spread <= COMPLEX_AGREE else len(ratios) / 2
    near = street["level"] if street else 1.0
    level = (n * raw + COMPLEX_STREET_WEIGHT * near) / (n + COMPLEX_STREET_WEIGHT)
    out.update(level=round(level, 4), factor=round(level ** COMPLEX_WEIGHT, 4), applied=True)
    return out

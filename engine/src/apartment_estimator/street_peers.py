"""Same-class neighbour streets, chosen by an AI judge, for streets with too few listings of their own.

A street with few listings (21 of the 29 test flats flagged "street unknown" on 11 Dec 2026 had a known street with
under 20 listings) used to be shrunk toward its whole neighbourhood. The user (11 Dec 2026): use neighbouring
streets, but only those of the same class, judged with knowledge, not by distance alone:
  - Vladimir Mayakovsky Street and Tsereteli Avenue are neighbours but not the same class (a quiet street against
    a loud main avenue): Tsereteli must not be used for Mayakovsky;
  - Paliashvili and Abashidze in Vake are the same class: a buyer looking at Abashidze would take Paliashvili.

The judge sees the flat's street and the other streets of its neighbourhood that have listings (names and counts,
never prices: it judges location and class, not which streets happen to match) and picks the nearby ones a buyer
would treat as the same. Only streets of the same neighbourhood are offered: a street's level in the table is
measured against its own neighbourhood, so levels from two neighbourhoods do not mix. The picks are cached in
data/street_peers.json; streets.street_level reads them (it never calls the model).
"""
from concurrent.futures import ThreadPoolExecutor
from datetime import date
import json
from pathlib import Path
import threading

from pydantic import BaseModel, Field

from apartment_estimator import streets

DATA = Path(__file__).resolve().parents[2] / "data"
CACHE = DATA / "street_peers.json"
NAMES = DATA / "street_names.json"   # "urban:street_id" -> the street's full name as the crawl's addresses give it
MIN_CANDIDATE_LISTINGS = 3   # a street needs this many listings to be offered as a peer
MAX_CANDIDATES = 150
_lock = threading.Lock()


class Peer(BaseModel):
    number: int = Field(description="the candidate's number in the list")
    why: str = Field(description="in a few words: where it is relative to the flat's street, and why it is the "
                                 "same class")


class Judgement(BaseModel):
    street_class: str = Field(description="what kind of street the flat's street is: e.g. quiet residential "
                                          "street of old Vake, a loud main avenue, a steep lane of Sololaki")
    known: bool = Field(description="false if you do not know where the flat's street is: then pick nothing")
    peers: list[Peer] = Field(description="the nearby streets of the same class, closest and most alike first; "
                                          "at most 6; empty if none")


PROMPT = """You are a Tbilisi residential property appraiser. A flat is on {street} in {neighbourhood}. Its
street has only {own} listings of its own, too few to know its price level, so we borrow listings from nearby
streets of the same class.

From the candidate streets below (other streets of {neighbourhood} that have listings), pick the ones that are
1. near the flat's street: next to it, crossing it, or a few minutes' walk away, and
2. the same class: a buyer looking for a flat on {street} would just as well take one there. Same prestige and
   kind of street: a quiet residential street is not the same class as a loud main avenue or highway beside it,
   a green, central or view street is not the same as a back street or one along a railway or a market.

Examples: Vladimir Mayakovsky Street and Tsereteli Avenue are neighbours but not the same class (quiet street
against a loud main avenue), so Tsereteli would not be picked for Mayakovsky. Paliashvili and Abashidze in Vake
are the same class: a buyer looking at Abashidze would take Paliashvili.

Use what you know of Tbilisi. Leave out any street you are not sure about: a wrong pick is worse than none. If
you do not know where {street} is, say so (known = false) and pick nothing.

Candidates (number. name: listings):
{candidates}"""


def _cache():
    return json.loads(CACHE.read_text()) if CACHE.exists() else {}


def build_names(crawl=DATA / "market_full.json.gz"):
    """data/street_names.json from the crawl: each street's most common address with the house number left out
    (the street table keeps only shortened names, e.g. "ლორთქიფანიძე გ", and none for some streets)."""
    import gzip
    import re
    from collections import Counter, defaultdict
    seen = defaultdict(Counter)
    for x in json.load(gzip.open(crawl))["listings"]:
        if x.get("urban_id") and x.get("street_id") and x.get("address"):
            name = re.sub(r"[\s,]*(N|№|#)?\s*\d+[\w/\-]*\s*$", "", x["address"].strip()).strip(" ,")
            if name:
                seen[f"{x['urban_id']}:{x['street_id']}"][name] += 1
    NAMES.write_text(json.dumps({k: c.most_common(1)[0][0] for k, c in seen.items()}, ensure_ascii=False, indent=0))


def _full_names():
    return json.loads(NAMES.read_text()) if NAMES.exists() else {}


def _names():
    """(urban_id, street_id) -> its names: the full one from the crawl's addresses, then the table's short ones."""
    out = {}
    for k, name in _full_names().items():
        u, sid = k.split(":")
        out.setdefault((int(u), int(sid)), []).append(name)
    for k, sid in streets.table()["names"].items():
        u, name = k.split("|", 1)
        out.setdefault((int(u), sid), []).append(name)
    return out


def label(names):
    """A readable street name: the full name from the addresses, with an English one beside it if there is one."""
    if not names:
        return "?"
    en = [n for n in names[1:] if n.isascii()]
    return names[0] + (f" ({max(en, key=len)})" if en and not names[0].isascii() else "")


def neighbourhood_name(urban_id):
    from apartment_estimator import myhome
    return next((n.title() for n, u in myhome.URBAN_IDS.items() if u == urban_id), f"neighbourhood {urban_id}")


def candidates(urban_id, street_id):
    """The other streets of the neighbourhood with listings: [(street_id, label, listings)], most listings first."""
    names = _names()
    out = []
    for key, rows in streets.table()["streets"].items():
        u, sid = (int(x) for x in key.split(":"))
        if u == urban_id and sid != street_id and len(rows) >= MIN_CANDIDATE_LISTINGS:
            out.append((sid, label(names.get((u, sid), [])), len(rows)))
    return sorted(out, key=lambda c: -c[2])[:MAX_CANDIDATES]


def peers(urban_id, street_id):
    """The cached judgement for a street, or None if it was never judged."""
    return _cache().get(f"{urban_id}:{street_id}")


def judge(urban_id, street_id, model, street_name=None, refresh=False):
    """Ask the model which nearby streets are the same class; cached. Returns the cached entry:
    {"street", "street_class", "known", "peers": [{"street_id", "name", "listings", "why"}], "model", "date"}."""
    key = f"{urban_id}:{street_id}"
    if not refresh and (hit := peers(urban_id, street_id)) is not None:
        return hit
    cands = candidates(urban_id, street_id)
    name = street_name or label(_names().get((urban_id, street_id), []))
    own = len(streets.table()["streets"].get(key, []))
    entry = {"street": name, "street_class": None, "known": False, "peers": [],
             "model": getattr(model, "model", None) or getattr(model, "model_name", None), "date": str(date.today())}
    if cands:
        text = PROMPT.format(street=name, neighbourhood=neighbourhood_name(urban_id), own=own,
                             candidates="\n".join(f"{i}. {c[1]}: {c[2]}" for i, c in enumerate(cands, 1)))
        j = model.with_structured_output(Judgement).invoke(text)
        entry |= {"street_class": j.street_class, "known": j.known,
                  "peers": [{"street_id": cands[p.number - 1][0], "name": cands[p.number - 1][1],
                             "listings": cands[p.number - 1][2], "why": p.why}
                            for p in (j.peers if j.known else [])[:6] if 1 <= p.number <= len(cands)]}
    with _lock:
        data = _cache()
        data[key] = entry
        CACHE.write_text(json.dumps(data, ensure_ascii=False, indent=1))
    return entry


def judge_many(pairs, model, workers=8):
    """Judge many (urban_id, street_id, name) at once (to fill the cache for a test set)."""
    with ThreadPoolExecutor(workers) as pool:
        return list(pool.map(lambda p: judge(p[0], p[1], model, p[2] if len(p) > 2 else None), pairs))

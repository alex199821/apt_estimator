"""The facts a listing's description states, and where they contradict the site's fields, the description wins.

The user, 11 Dec 2026: "if facts in parameters and description don't match, we replace parameters with the
description's data, because the description is always more correct". Agents fill the site's fields carelessly
(apt_083: listed as an old building, the text says "newly built residential complex"; apt_056: listed in Vake, the
text puts it "at the main entrance to Lisi"), while the description is what the seller wrote about the flat.

    stated = read([(listing_id, text)])[listing_id]     # the AI reads the description (cached)
    fixed, changes = reconcile(listed, stated)           # the description's value wherever it contradicts

listed / fixed: {"neighbourhood", "area", "floor", "total_floors", "building", "rooms", "bedrooms"}.
Gemini reads each description once (cached by listing ID and text in data/listing_facts.json); code compares.
"""
import hashlib
import json
from pathlib import Path
import re
import threading
from concurrent.futures import ThreadPoolExecutor

from pydantic import BaseModel, Field

from apartment_estimator.myhome import URBAN_IDS

CACHE = Path(__file__).resolve().parents[2] / "data" / "listing_facts.json"
MODEL = "google_genai:gemini-3.8-flash"
NEIGHBOURHOODS = sorted(URBAN_IDS)
# Names that are also whole districts in everyday speech: "in Saburtalo" for a flat in Vedzisi is no contradiction.
# They count only when they point to another of the site's districts (DISTRICT below).
BROAD = {"saburtalo", "vake", "isani", "samgori", "gldani", "nadzaladevi", "didube", "chugureti", "krtsanisi",
         "mtatsminda", "old tbilisi", "didgori"}
# The site's district of each neighbourhood (from the 10 Dec 2026 crawl)
DISTRICT = {
    **dict.fromkeys(["avchala", "gldani", "gldanula", "zahesi", "tbilisi sea", "temqa", "koniaki village", "lotkini",
                     "mukhiani", "nadzaladevi", "sanzona", "gldani village"], "Gldani-Nadzaladevi"),
    **dict.fromkeys(["didube", "digomi", "kukia", "svanetis ubani", "chugureti", "ivertuban"], "Didube-Chugureti"),
    **dict.fromkeys(["bagebi", "didi digomi", "digomi 1-9", "vake", "vashlijvari", "vedzisi", "tkhinvali", "lisi lake",
                     "nutsubidze plateau", "saburtalo", "sop. dighomi", "dighomi tchala", "koshigora", "didgori",
                     "turtle lake", "mukhatgverdi", "mukhattskaro"], "Vake-Saburtalo"),
    **dict.fromkeys(["airport village", "vazisubani", "varketili", "isani", "lilo", "mesame masivi", "navtlugi",
                     "orkhevi", "samgori", "ponichala", "moscow ave", "africa"], "Isani-Samgori"),
    **dict.fromkeys(["ortachala", "abanotubani", "avlabari", "elia", "vera", "krtsanisi", "mtatsminda", "sololaki",
                     "old tbilisi"], "Old Tbilisi"),
}


class Stated(BaseModel):
    n: int = Field(description="the listing's number in the list")
    neighbourhood: str | None = Field(description=(
        "The neighbourhood the description says the flat or its building IS in or located at, as one name from the "
        "list given: \"in X\", \"at X\", \"at the (main) entrance to X\", \"on the shore of X\" all place it in X. "
        "Null if the text names none, or only one the flat is near, next to, minutes from, or has a view of (\"near "
        "Vake Park\" is not Vake). When the text says both that the building is near X and that it is at X, it is "
        "in X. Lisi and Lisi Lake (ლისი, ლისის ტბა) are \"lisi lake\"; Turtle Lake (კუს ტბა) is \"turtle lake\". "
        "Names on the site: the Dighomi massif (დიღმის მასივი, \"Dighomi "
        "Massive\", its quarters) is \"digomi\"; Didi Dighomi (დიდი დიღომი) is \"didi digomi\"; \"digomi 1-9\" only "
        "when the text says Digomi 1-9 or Bob Walsh Street; \"Dighomi\" alone is null (it could be any of them)."))
    area: float | None = Field(description=(
        "The flat's total area in m2 as the text states it. Null if not stated, and null when the text gives only "
        "parts (a living area, \"s.f.\", plus a basement, balcony, veranda or terrace) without the total: never "
        "report a part as the total."))
    floor: int | None = Field(description="The floor the flat is on, as the text states it (\"6/14\" -> 6). Null if not "
                                          "stated or only as ground or zero floor.")
    total_floors: int | None = Field(description="The number of floors of the building as the text states it (\"6/14\" "
                                                 "or \"14-storey\" -> 14). Null if not stated.")
    building: str | None = Field(description=(
        "\"new\" if the text says the building is new: newly built, a new or modern residential complex, recently "
        "commissioned, under construction. \"old\" if it says it is a Soviet-era or older building: Khrushchev, Czech, "
        "Moscow, Lvov or Tbilisi project, Stalin-era, an old Tbilisi house. Null if the text does not say."))
    rooms: int | None = Field(description=(
        "The number of rooms the flat has now, living room included, as the text states it (\"3-room\" -> 3; \"a "
        "1-room flat converted into 2\" -> 2). Null if not stated."))
    bedrooms: int | None = Field(description="The number of bedrooms as the text states it. Null if not stated.")


class Batch(BaseModel):
    items: list[Stated]


PROMPT = ("Below are descriptions of apartments for sale in Tbilisi. For each, give the facts the description itself "
          "states about the flat: its neighbourhood, area, floor, the building's number of floors, new or old building, "
          "rooms and bedrooms. Only what the text says; never guess. Neighbourhood names to choose from: "
          + ", ".join(NEIGHBOURHOODS) + "\n\n")

_lock = threading.Lock()
_cache = None


# Bumped when the questions change, so every description is read again: 2 = "at the entrance to X" places the flat
# in X (12 Dec 2026: apt_056's "at the main entrance to Lisi" was read as only near Lisi, so it stayed in Vake)
VERSION = 2


def _key(listing_id, text):
    return f"{listing_id}:v{VERSION}:{hashlib.sha1((text or '').encode()).hexdigest()[:10]}"


def _load():
    global _cache
    if _cache is None:
        _cache = json.loads(CACHE.read_text()) if CACHE.exists() else {}
    return _cache


def read(rows, model=None):
    """rows: [(listing_id, description)] -> {listing_id: stated facts}. One model call per 15 descriptions."""
    from apartment_estimator.model import get_model
    cache = _load()
    todo = [(i, t) for i, t in rows if t and t.strip() and _key(i, t) not in cache]
    if todo:
        model = model or get_model(name=MODEL, timeout=120)

        def one(batch):
            body = "\n\n".join(f"[{n}]\n{t[:2500]}" for n, (_, t) in enumerate(batch, 1))
            out = model.with_structured_output(Batch).invoke(PROMPT + body)
            with _lock:
                for it in out.items:
                    if 1 <= it.n <= len(batch):
                        i, t = batch[it.n - 1]
                        cache[_key(i, t)] = it.model_dump(exclude={"n"})
        with ThreadPoolExecutor(6) as pool:
            list(pool.map(one, [todo[k:k + 15] for k in range(0, len(todo), 15)]))
        with _lock:
            CACHE.write_text(json.dumps(cache, ensure_ascii=False))
    return {i: cache.get(_key(i, t)) or {} for i, t in rows}


# A "high first floor" (მაღალი პირველი სართული) is the first floor of flats above a ground floor of shops, a lobby or a
# half-basement: when the listing puts it higher, the listing's floor stays (16 Dec 2026: new_118, listed 2/5, "a high
# first floor ... below it are commercial spaces, a hotel", was read as floor 1 and cut as a dark ground floor, -33.2%
# against the bank; on floor 2 -13.2%).
HIGH_FIRST = re.compile(r"მაღალ\w*\s+(1|პირველ)\S*\s+სართ|high\s+(1st|first)\s+floor|высок\w*\s+(1|перв)\S*\s+этаж", re.I)


def reconcile(listed, stated, text=None):
    """(fixed, changes): the listed facts with the description's value wherever the two contradict, or where the
    listing gives none. text: the description, for HIGH_FIRST."""
    fixed, changes = dict(listed), []

    def put(field, value, why=""):
        changes.append(f"{field}: listing says {listed.get(field)}, description says {value}{why}")
        fixed[field] = value

    name = (stated.get("neighbourhood") or "").strip().lower()
    here = (listed.get("neighbourhood") or "").strip().lower()
    if name in URBAN_IDS and name != here:
        broad_same = name in BROAD and DISTRICT.get(name) and DISTRICT.get(name) == DISTRICT.get(here)
        if not broad_same:
            put("neighbourhood", name)
    area = stated.get("area")
    if area and listed.get("area") and abs(area - listed["area"]) > max(1.0, 0.02 * listed["area"]) and 10 <= area <= 1000:
        put("area", area)
    floors = stated.get("total_floors")
    if floors and 1 <= floors <= 60 and floors != listed.get("total_floors"):
        put("total_floors", floors)
    floor = stated.get("floor")
    high_first = floor == 1 and (listed.get("floor") or 0) > 1 and text and HIGH_FIRST.search(text)
    if floor and floor >= 1 and floor != listed.get("floor") and floor <= (fixed.get("total_floors") or 99) and not high_first:
        put("floor", floor)
    if stated.get("building") in ("new", "old") and stated["building"] != listed.get("building"):
        put("building", stated["building"])
    for field in ("rooms", "bedrooms"):
        v = stated.get(field)
        if v and 0 < v < 20 and v != listed.get(field):
            put(field, v)
    return fixed, changes

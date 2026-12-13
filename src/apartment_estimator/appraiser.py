"""The AI appraiser (11 Dec 2026): the bank's market approach done by the model, on top of the comparables.

The bank's figure lands anywhere in a flat's comparables' adjusted spread (its percentile is about uniform over the
114 test flats), so their median cannot place the flat; a bank appraiser does, by choosing the few listings most like
it (same building, street, quality) and adjusting for what differs. The model is given the flat (facts, description,
photo readings, what the research found, optionally its photos) and the closest candidate comparables (facts, text,
photo reading, asking and adjusted $/m2, optionally photos), never the flat's own price. Its figure is blended with
the comparables' median (BLEND_WEIGHT): its shift from the median points toward the bank (correlation +0.38 to +0.44
on the test flats), and the two errors are partly independent. Measured with scripts/ai_appraiser.py.
"""
import json
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from pydantic import BaseModel, Field

from apartment_estimator import estimate as E
from apartment_estimator import photos

LEVELS_PATH = Path(__file__).resolve().parents[2] / "data" / "photo_levels.json"
CANDIDATES = 24        # text-only candidates
PHOTO_CANDIDATES = 12  # with photos
PHOTOS_EACH = 3
SUBJECT_PHOTOS = 8
# Weight of the appraiser's figure against the comparables' median (log blend). Leave-one-out on the 114 test flats
# (scripts/ai_appraiser.py runs, 11 Dec 2026): 0.25 was the most chosen; within 5% 48 -> 51-52, within 10% 76 -> 82.
BLEND_WEIGHT = 0.25
# Each candidate labelled by its street: the flat's own, a same-class street nearby (street_peers: an AI judge's
# picks, cached per street), or another street of the neighbourhood; same-class streets rank with the flat's own.
# 3 runs each on the 114 test flats at weight 0.25 (11 Dec 2026): within 5% 47/47/47 -> 48/48/48 (averaged 46 -> 49),
# within 10% 82 -> 80.
STREET_CLASS = True
STREET_NOTE = ("\nEach candidate's \"street\" says whether it is on the flat's own street, on a nearby street of "
               "the same class (a buyer of this flat would take a flat there too), or on another street of the "
               "neighbourhood. Prefer the first two; a street of another class (a loud avenue beside a quiet street, "
               "a back street beside a prime one) needs an adjustment for it, or should not be picked.\n")


class Pick(BaseModel):
    id: int = Field(description="the comparable's listing id")
    weight: float = Field(description="its weight in the final figure; the picks' weights sum to 1")
    adjustment_pct: float = Field(description="percent to add to its adjusted $/m2 for what still differs (location in "
                                  "the neighbourhood, building quality and class, renovation quality, view, layout): "
                                  "+5 if the flat is worth 5% more per m2 than this comparable, -5 if less")
    why: str = Field(description="one sentence: why it is comparable and what the adjustment is for")


class Appraisal(BaseModel):
    picks: list[Pick] = Field(description="the 3 to 6 listings most like the flat, as a bank appraiser would choose")
    usd_m2: float = Field(description="the flat's asking-market $/m2: the picks' adjusted $/m2 after your adjustments, "
                          "weighted")
    reasoning: str = Field(description="two or three sentences: where the flat sits against its comparables, and why")


PROMPT = """You are a bank appraiser in Tbilisi. Value the flat below by the market approach, as Georgian banks do:
choose the 3 to 6 listings that are most like it (the same building or complex first, then the same street, then the
same quality of building and renovation, size and floor), adjust each for what still differs, and weight them.

Each candidate already carries "adjusted_usd_m2": its asking $/m2 adjusted by our rules to the flat's renovation
level, floor and size. Your adjustment_pct is for what those rules miss: the exact location and building (a premium
complex, a worn 2000s block, low-rise against towers), the quality of the renovation and of the building, the view,
the layout. Use the listings' texts and photo readings. Prefer close matches over many; give a different weight
only for a reason.

THE FLAT
{flat}

CANDIDATE COMPARABLES (asking prices; the flat's own listings are not among them)
{candidates}
"""

_levels = None


def photo_levels():
    global _levels
    if _levels is None:
        _levels = json.loads(LEVELS_PATH.read_text()) if LEVELS_PATH.exists() else {}
    return _levels


def peer_streets(subject):
    """street_id -> the judge's reason, for the flat's same-class streets nearby (from the cache only)."""
    if not (STREET_CLASS and subject.urban_id and subject.street_id):
        return {}
    from apartment_estimator import street_peers
    judged = street_peers.peers(subject.urban_id, subject.street_id) or {}
    return {p["street_id"]: p["why"] for p in judged.get("peers") or []}


def street_line(subject):
    """The flat's street as the judge sees it, for the flat's brief; "" when not judged or not known."""
    if not (STREET_CLASS and subject.urban_id and subject.street_id):
        return ""
    from apartment_estimator import street_peers
    judged = street_peers.peers(subject.urban_id, subject.street_id) or {}
    if not judged.get("known"):
        return ""
    return (f"\nits street: {judged.get('street_class')}; same-class streets nearby (a buyer here would take a flat "
            f"there too): " + ("; ".join(p["name"] for p in judged.get("peers") or []) or "none"))


def street_of(subject, listing, peers):
    if bool(subject.street_id) and listing.get("street_id") == subject.street_id:
        return "same street"
    if listing.get("street_id") in peers:
        return f"same-class street nearby ({peers[listing['street_id']]})"
    return "other street of the neighbourhood (not judged the same class)"


def rank(subject, listing, peers=None):
    """Closest first: same street (or a same-class one) and building height, same street, same renovation class,
    nearest size."""
    same_street = bool(subject.street_id) and listing.get("street_id") == subject.street_id
    if peers:
        same_street = same_street or listing.get("street_id") in peers
    same_height = listing.get("total_floors") == subject.total_floors
    same_class = E.condition_class(E.condition_of(listing)) == E.condition_class(subject.condition)
    return (not (same_street and same_height), not same_street, not same_class,
            abs((listing.get("area") or 0) / subject.area - 1))


def candidate_facts(listing, comparable, subject, peers=None):
    lv = photo_levels().get(str(listing["id"])) or {}
    where = {"street": street_of(subject, listing, peers or {})} if STREET_CLASS else \
        {"same_street": bool(subject.street_id) and listing.get("street_id") == subject.street_id}
    return {"id": listing["id"], "address": listing.get("address"), **where,
            "area_m2": listing.get("area"), "floor": f"{listing.get('floor')}/{listing.get('total_floors')}",
            "rooms": listing.get("room"), "condition": comparable["condition"],
            "photo_reading": (lv.get("description") or listing.get("photo_description") or "")[:300] or None,
            "text": E.text_of(listing)[:400], "ask_usd_m2": comparable["ask_usd_m2"],
            "adjusted_usd_m2": comparable["adjusted_usd_m2"]}


def appraise(subject, listings, result, flat_text, model, subject_photos=None):
    """{"usd_m2", "picks", "reasoning", "candidates"} in the comparables' units (adjusted asking $/m2, before the
    street factor and the bank step), or None. subject_photos: the flat's photo links or files; with them, the
    candidates' photos are shown too (listings from the live search carry "images")."""
    by_id = {x["id"]: x for x in listings}
    used = {c["id"]: c for c in result.get("comparables", []) if not c.get("outlier") and c["id"] in by_id}
    peers = peer_streets(subject)
    flat_text = flat_text + street_line(subject)
    pool = sorted((by_id[i] for i in used), key=lambda x: rank(subject, x, peers))
    with_photos = bool(subject_photos)
    if with_photos:
        pool = [x for x in pool if x.get("images")][:PHOTO_CANDIDATES]
    else:
        pool = pool[:CANDIDATES]
    if not pool:
        return None
    cands = {x["id"]: candidate_facts(x, used[x["id"]], subject, peers) for x in pool}
    note = STREET_NOTE if STREET_CLASS else ""
    if not with_photos:
        message = PROMPT.format(flat=flat_text, candidates=json.dumps(list(cands.values()), ensure_ascii=False,
                                                                      indent=0)) + note
    else:
        head = PROMPT.split("CANDIDATE COMPARABLES")[0].format(flat=flat_text) + note
        content = [{"type": "text", "text": head + "\nThe flat's photos follow, then each candidate's facts and first photos."}]
        with ThreadPoolExecutor(8) as pool_:
            own = list(pool_.map(lambda u: photos._try(photos._download, photos.thumbnail(u) if str(u).startswith("http") else u),
                                 list(subject_photos)[:SUBJECT_PHOTOS]))
        content += [{"type": "image_url", "image_url": {"url": i}} for i in own if i]
        for x in pool:
            content.append({"type": "text", "text": "CANDIDATE " + json.dumps(cands[x["id"]], ensure_ascii=False)})
            urls = [i.get("large") for i in x["images"] if isinstance(i, dict) and i.get("large")][:PHOTOS_EACH]
            with ThreadPoolExecutor(PHOTOS_EACH) as pool_:
                imgs = list(pool_.map(lambda u: photos._try(photos._download, photos.thumbnail(u)), urls))
            content += [{"type": "image_url", "image_url": {"url": i}} for i in imgs if i]
        message = [{"role": "user", "content": content}]
    ans = model.with_structured_output(Appraisal).invoke(message)
    picks = [p for p in ans.picks if p.id in cands]
    weight = sum(max(p.weight, 0) for p in picks)
    if not weight:
        return None
    level = sum(cands[p.id]["adjusted_usd_m2"] * (1 + p.adjustment_pct / 100) * max(p.weight, 0) for p in picks) / weight
    return {"usd_m2": level, "model_usd_m2": ans.usd_m2, "picks": [p.model_dump() for p in picks],
            "reasoning": ans.reasoning, "candidates": len(cands), "with_photos": with_photos}


def blended_level(median_level, appraiser_level, weight=BLEND_WEIGHT):
    """The comparables' median and the appraiser's figure, blended in logs (geometric)."""
    return median_level ** (1 - weight) * appraiser_level ** weight

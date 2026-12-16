"""Which kind of old building a flat is in, as an experienced Tbilisi appraiser would judge it from its facts and
description (the AI, Flash Lite): pre-1921 house, Stalin-era, Khrushchev, Czech, other Soviet, or unclear, with how
sure it is and why. Saved by the flat's key (data/house_types.json).

Used for the user's rule (17 Dec 2026): "stalin era buildings should be priced between old built soviet and new built
buildings ... no matter what i know that is right" (tools.STALIN_BETWEEN). Sorting the comparable ads the same way
(step 1 of the agentic appraiser) was tested and removed (NEXT_STEPS.md).
"""
import json
from pathlib import Path
import threading
from typing import Literal

from pydantic import BaseModel

from apartment_estimator.model import LITE_MODEL, get_model

CACHE = Path(__file__).resolve().parents[2] / "data" / "house_types.json"
MODEL = LITE_MODEL

# The kinds of old (pre-2000) buildings in Tbilisi. Stalin-era blocks are premium and never lumped with the other
# Soviet blocks (the user, 15 Dec 2026).
TYPES = ("pre_1921", "stalin", "khrushchev", "czech", "other_soviet", "unclear")
GUIDE = """Kinds of old buildings in Tbilisi:
- pre_1921: a house from before 1921 (Tsarist era): an Italian yard / Tbilisi yard house, an old two- or three-storey
  brick house with wooden balconies, mostly in Sololaki, Mtatsminda, Vera, Chugureti, Old Tbilisi, Avlabari.
- stalin: a Stalin-era block (about 1935-1958), "stalinka": solid brick or stone, ceilings about 3-3.5 m or "high
  ceilings", thick walls, ornate facade, often 4-8 storeys on main avenues and squares (Kostava, Pekini, Chavchavadze,
  Heroes Square, Vake, Vera). A premium class.
- khrushchev: a Khrushchev-era block (about 1958-1970), "khrushchevka": 4-5 storeys, low ceilings (~2.5 m), small
  kitchen, no lift.
- czech: a "Czech project" block (1970s-80s), usually 9-16 storeys, panel or brick.
- other_soviet: another Soviet project: Moscow, Lvov, Kavlashvili, Tukhareli, Leningrad, "city"/"urban" project,
  Metromsheni, late Soviet 9-16 storey blocks not named as Czech, Soviet-era private buildings.
- unclear: the clues do not settle it.
Judge from every clue the ad gives (words, ceiling height, walls, storeys, lift, the street, the era, the look it
describes), as an experienced Tbilisi appraiser would. Never decide from the number of storeys alone: with nothing
else, answer unclear."""


_lock = threading.Lock()
_cache = None


def cache():
    global _cache
    if _cache is None:
        _cache = json.loads(CACHE.read_text()) if CACHE.exists() else {}
    return _cache


def save():
    with _lock:
        CACHE.write_text(json.dumps(cache(), ensure_ascii=False))


SUBJECT_PROMPT = ("You are an experienced Tbilisi appraiser. Say what kind of old building this flat for sale is in."
                  "\n\n" + GUIDE + "\n\nThe flat:\n")


class SubjectKind(BaseModel):
    house_type: Literal[TYPES]
    sure: Literal["high", "medium", "low"]
    reason: str


def of_subject(key, facts_text, model=None):
    """The flat's own kind of building, from its facts and description; saved under its key."""
    saved = cache().get(f"subject:{key}")
    if saved:
        return saved
    model = model or get_model(name=MODEL, timeout=120, temperature=0)
    try:
        out = model.with_structured_output(SubjectKind).invoke(SUBJECT_PROMPT + facts_text[:4000]).model_dump()
    except Exception:
        return None
    with _lock:
        cache()[f"subject:{key}"] = out
    save()
    return out

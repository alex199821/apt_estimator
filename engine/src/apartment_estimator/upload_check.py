"""What an upload (description and photos) lacks before it is priced (the user, 17 Dec 2026: "when uploading
apartment listing for eval ai has to check if it lacks any information and if it does it should tell us we can
submit it like this but for more precise outcome we would need more data"; "answer should be quick").

One Gemini Flash Lite call, no thinking, reads the text for the facts the price uses and sorts the photos (each
shrunk to PHOTO_SIZE px) by what they show. check() answers:

    {"can_price": bool,
     "missing_required":    [{"item", "message"}],   the price cannot be made without these (as the upload refuses)
     "missing_recommended": [{"item", "message"}],   the price is less precise without these, most useful first
     "found": {...}, "photos": {"outside": 1, "kitchen": 0, ...}, "seconds": 3.1}

Only facts the engine uses are asked for (neighbourhood, size, floors, old or new, interior photos are required;
the building's outside, rooms, kitchen and bathroom photos, building type, address, a new flat's condition, terrace,
rooms, lift, legal status, year, special cases are recommended). Nothing is priced and nothing is saved.
"""
import base64
from concurrent.futures import ThreadPoolExecutor
import io
from pathlib import Path
import time
from typing import Literal

from pydantic import BaseModel, Field

from apartment_estimator import myhome
from apartment_estimator.model import LITE_MODEL, get_model

PHOTO_SIZE = 512          # px on the longer side: enough to tell a kitchen from a facade, and quick
MAX_PHOTOS = 40
NEIGHBOURHOODS = sorted(myhome.URBAN_IDS)
PHOTO_KINDS = ("outside", "entrance_or_stairs", "living_room", "bedroom", "kitchen", "bathroom",
               "balcony_or_terrace", "view", "floor_plan", "document", "other")
INTERIOR = ("living_room", "bedroom", "kitchen", "bathroom")

NotStated = Literal["not_stated"]


class Reading(BaseModel):
    neighbourhood: str | None = Field(description="The neighbourhood the flat is in, as ONE name from the list given, "
                                                  "or null when the text names none or none of the list")
    area_m2: float | None = Field(description="The flat's total area in m2, when stated")
    floor: int | None = Field(description="The flat's floor, when stated")
    floors_total: int | None = Field(description="How many floors the building has, when stated")
    building: Literal["old", "new", "not_stated"] = Field(
        description="old: Soviet-era or older building; new: built after the Soviet era (a new building, a "
                    "complex, white/black/green frame); not_stated when the text does not tell")
    rooms: int | None = Field(description="Number of rooms, when stated")
    bedrooms: int | None = Field(description="Number of bedrooms, when stated")
    street: str | None = Field(description="The street, when stated")
    house_number: str | None = Field(description="The building's number on the street, when stated")
    old_building_type: Literal["stalin", "khrushchev", "czech_project", "pre_1921", "other_soviet", "not_stated"] = \
        Field(description="For an old building: its kind when the text names it (Stalin-era / stalinka, "
                          "Khrushchev-era / khrushchevka, Czech project, built before 1921, another Soviet series)")
    complex_name: str | None = Field(description="For a new building: the complex's or project's name, when stated")
    developer: str | None = Field(description="For a new building: the developer or builder, when stated")
    new_condition: Literal["white_frame", "black_frame", "green_frame", "renovated", "not_stated"] = Field(
        description="For a new building, the flat's state as the TEXT says: white frame, black frame, green frame, "
                    "or renovated / furnished")
    outdoor: Literal["with_m2", "without_m2", "none"] = Field(
        description="A terrace, veranda or balcony: with_m2 when the text gives its size, without_m2 when it is "
                    "mentioned without size, none when not mentioned")
    lift: Literal["yes", "no", "not_stated"] = Field(description="Whether the building has a lift, as stated")
    legal_status: Literal["residential", "non_residential", "not_stated"] = Field(
        description="residential, or non_residential (hotel, commercial or non-living status), as stated")
    year: Literal["stated", "under_construction", "not_stated"] = Field(
        description="For a new building: stated when the year it was built is given, under_construction when it is "
                    "not finished")
    special_cases_mentioned: bool = Field(
        description="True when the text says whether the flat is an attic or mansard, a half-basement, a duplex, "
                    "has a storeroom or basement, or has area added later; also True when it clearly says it is "
                    "none of these")
    photo_kinds: list[Literal[PHOTO_KINDS]] = Field(
        description="One label per photo, in the order given: what the photo mainly shows")


PROMPT = """You check an apartment listing in Tbilisi before it is priced. Read the description (Georgian, English or \
Russian) and say which facts it states; never guess a fact the text does not give. Then label every photo, in \
order, with what it mainly shows: outside (the building's facade or exterior), entrance_or_stairs, living_room, \
bedroom, kitchen, bathroom, balcony_or_terrace, view (out of a window), floor_plan, document, other.

Neighbourhoods (answer with one of these exactly, or null): {neighbourhoods}

Description:
{description}

There are {n} photos."""

REQUIRED_MESSAGES = {
    "neighbourhood": "Name the neighbourhood (for example Saburtalo, Vake, Didi Dighomi): the flat is compared with ads there.",
    "area_m2": "Give the flat's size in m2.",
    "floor": "Give the flat's floor.",
    "floors_total": "Give how many floors the building has.",
    "building": "Say whether it is an old (Soviet-era) or a new building: they are separate markets.",
    "interior_photos": "Add at least one photo of the inside of the flat.",
}


def _recommended(r, kinds, has_photos):
    """[(item, message)] the price would be more precise with, most useful first."""
    out = []
    count = {k: kinds.count(k) for k in PHOTO_KINDS}
    rooms_shown = count["living_room"] + count["bedroom"]
    if not count["outside"]:
        out.append(("outside_photo", "Add a photo of the building from outside: it shows the building's age and "
                                     "quality, which moves the price."))
    if has_photos and (not count["kitchen"] or not count["bathroom"] or rooms_shown < 2):
        lacking = [w for w, ok in (("the kitchen", count["kitchen"]), ("the bathroom", count["bathroom"]),
                                   ("each room", rooms_shown >= 2)) if not ok]
        out.append(("inside_photos", f"Add photos of {', '.join(lacking)}: the renovation level is judged from them "
                                     "and is the biggest single difference in price."))
    if r.building == "old" and r.old_building_type == "not_stated":
        out.append(("building_type", "Say what kind of old building it is (Stalin-era, Khrushchev-era, Czech "
                                     "project, built before 1921): Stalin-era buildings are priced higher."))
    if r.building == "new" and not (r.complex_name or r.developer):
        out.append(("complex", "Name the complex or the developer: well-known complexes are priced from their own "
                               "ads."))
    if not (r.street and r.house_number):
        out.append(("address", "Give the street and house number: prices differ street by street, and nearby ads "
                               "are used."))
    if r.building == "new" and r.new_condition == "not_stated":
        out.append(("condition", "Say the flat's state: white frame, black frame, green frame or renovated: it is "
                                 "a large difference for new flats."))
    if r.building == "new" and r.year == "not_stated":
        out.append(("year", "Say the year the building was finished, or that it is under construction."))
    if r.outdoor == "without_m2":
        out.append(("terrace_m2", "Give the terrace's or balcony's size in m2: terraces add part of their area to "
                                  "the price."))
    if r.rooms is None and r.bedrooms is None:
        out.append(("rooms", "Give the number of rooms and bedrooms."))
    if r.lift == "not_stated" and (r.floor or 0) >= 4:
        out.append(("lift", "Say whether the building has a lift."))
    if r.legal_status == "not_stated":
        out.append(("legal_status", "Say whether it is registered as residential or non-residential (hotel or "
                                    "commercial status): banks value non-residential lower."))
    if not r.special_cases_mentioned:
        out.append(("special_cases", "If the flat is an attic or mansard, a half-basement or a duplex, has a "
                                     "storeroom or basement, or has area added later, say so."))
    return out


def _small(path):
    from PIL import Image
    im = Image.open(path).convert("RGB")
    im.thumbnail((PHOTO_SIZE, PHOTO_SIZE))
    buf = io.BytesIO()
    im.save(buf, "JPEG", quality=80)
    return f"data:image/jpeg;base64,{base64.b64encode(buf.getvalue()).decode()}"


def _readable(path):
    try:
        return _small(path)
    except Exception:  # not an image after all: it is left out, and the photo count says so
        return None


def check(description, photo_paths, model=None):
    started = time.time()
    text = (description or "").strip()
    paths = [Path(p) for p in (photo_paths or [])][:MAX_PHOTOS]
    with ThreadPoolExecutor(8) as pool:
        images = [i for i in pool.map(_readable, paths) if i]
    model = model or get_model(name=LITE_MODEL, temperature=0, timeout=40)
    prompt = PROMPT.format(neighbourhoods=", ".join(NEIGHBOURHOODS), description=text or "(empty)", n=len(images))
    content = [{"type": "text", "text": prompt}] + [{"type": "image_url", "image_url": {"url": i}} for i in images]
    r = model.with_structured_output(Reading).invoke([{"role": "user", "content": content}])
    kinds = list(r.photo_kinds)[:len(images)] + ["other"] * max(len(images) - len(r.photo_kinds), 0)
    hood = (r.neighbourhood or "").strip().lower()
    found = {"neighbourhood": hood.title() if hood in myhome.URBAN_IDS else None, "area_m2": r.area_m2,
             "floor": r.floor, "floors_total": r.floors_total,
             "building": None if r.building == "not_stated" else r.building, "rooms": r.rooms,
             "bedrooms": r.bedrooms, "street": r.street, "house_number": r.house_number,
             "building_type": None if r.old_building_type == "not_stated" else r.old_building_type,
             "complex": r.complex_name, "developer": r.developer,
             "condition": None if r.new_condition == "not_stated" else r.new_condition}
    interior = sum(kinds.count(k) for k in INTERIOR)
    required = [k for k in ("neighbourhood", "area_m2", "floor", "floors_total", "building") if found[k] is None]
    if not interior:
        required.append("interior_photos")
    return {"can_price": not required,
            "missing_required": [{"item": k, "message": REQUIRED_MESSAGES[k]} for k in required],
            "missing_recommended": [{"item": k, "message": m} for k, m in _recommended(r, kinds, bool(images))],
            "found": found,
            "photos": {"sent": len(paths), "read": len(images), **{k: kinds.count(k) for k in PHOTO_KINDS}},
            "seconds": round(time.time() - started, 1)}

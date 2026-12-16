"""The tested pricing pipeline, one flat at a time: the listing's facts and photos in, the quote out.

Moved here from scripts/blind_test.py on 16 Dec 2026 (the user: "Yes, do it": the engine prices a link the way the
tests measured), so the blind test and the quote service run the same code. run_one(blind, answer, model):
  blind   the flat's facts with every price, valuation and contact removed (listing_source.to_blind builds it from a
          live link; data/apartments_blind.json holds the test flats), photos saved in data/photos/<key>/
  answer  {"id": listing id, "url", "duplicate_listings": [...], "bank": {"usd", "basis"} or None}: the flat's own
          listings are kept out of its comparables; the bank figure only grades a test, never prices
  model   the agent's chat model (model.get_model())
Photo checks run on Flash Lite; every saved verdict (photo levels, eras, grades, first floors) is kept by key.
"""
import copy
import threading
import json
import sys
import time
from types import SimpleNamespace
from pathlib import Path

from langchain.agents import create_agent
from langchain.tools import tool

from apartment_estimator.estimate import (first_floor_kind)
from apartment_estimator.model import LITE_MODEL, get_model
from apartment_estimator import photos
from apartment_estimator.photos import assess_condition
from apartment_estimator import house_types, myhome, research, reposts, tools
from apartment_estimator import estimate as E
from apartment_estimator.tools import estimate_price

DATA = Path(__file__).resolve().parents[2] / "data"
# Three readers the pipeline loads live in scripts/ (building_names, description_facts, measure_first_floor): the
# blind test found them next to itself; a quote from the engine finds them here (16 Dec 2026: the first live quote
# stopped on "No module named 'description_facts'")
SCRIPTS = Path(__file__).resolve().parents[2] / "scripts"
if str(SCRIPTS) not in sys.path:
    sys.path.append(str(SCRIPTS))
PHOTO_DIR = DATA / "photos"  # each apartment's saved photos (scripts/download_photos.py)
SUBJECT_LEVELS = photos.LevelCache(photos.SUBJECT_CACHE)  # each apartment's photo level, decided once
RECHECK_PHOTOS = False  # --recheck-photos: decide the levels again (and replace the saved ones)
# A new building that its photos show is a poor-quality build is priced halfway to old (Soviet) buildings
# (photos.subject_build_quality, tools.estimate_price poor_build; 12 Dec 2026, for apt_077)
POOR_BUILD = False  # off since 16 Dec 2026 with tools.POOR_BUILD_CUT: the photo check is not needed
# Each new-building apartment's building era and class, from its photos and its reposts' photos (majority of 3
# checks), decided once and reused: {blind key: {"era", "building_class", "building_shown", "evidence", "votes",
# "photos", "reposts"}}
SUBJECT_ERAS = DATA / "photo_era_subjects_v2.json"
_era_lock = threading.Lock()


def building_era_of(blind, repost_ids, captured):
    """The building's era and class for a new-building apartment: saved, or judged from its photos and the photos
    of its reposts (their pages read for photos only; prices never leave reposts.py), then saved."""
    if blind["apartment"]["building"] != "new":
        return None
    with _era_lock:
        saved = json.loads(SUBJECT_ERAS.read_text()) if SUBJECT_ERAS.exists() else {}
    if blind["key"] in saved and not RECHECK_PHOTOS:
        captured["era_cached"] = True
        return saved[blind["key"]]
    try:
        pages = reposts.read(repost_ids)
        own = subject_photos(blind)
        urls = reposts.unique_photos(own, [u for _, s in pages for u in reposts.photo_urls(s)])
        era = photos.subject_era(urls, get_model(timeout=180, temperature=0, name=LITE_MODEL))  # Flash Lite, 16 Dec 2026
    except Exception as e:
        captured["era_error"] = f"{type(e).__name__}: {e}"
        return None
    if era:
        era |= {"photos": len(urls), "own_photos": len(own), "reposts": [i for i, _ in pages]}
        with _era_lock:
            saved = json.loads(SUBJECT_ERAS.read_text()) if SUBJECT_ERAS.exists() else {}
            saved[blind["key"]] = era
            SUBJECT_ERAS.write_text(json.dumps(saved, ensure_ascii=False, indent=1))
    captured["era_cached"] = False
    return era

# Each new-building apartment's construction quality (photos.subject_build_quality: poor or not, majority of 3
# checks on its photos and its reposts' photos), decided once and reused: {blind key: {"poor", "votes", "evidence"}}
SUBJECT_BUILDS = DATA / "photo_build_quality_subjects.json"


def build_quality_of(blind, repost_ids, captured):
    """Whether a new-building apartment's building is a poor-quality build: saved, or judged from its photos and
    its reposts' photos, then saved. None for an old building or when it cannot be judged."""
    if blind["apartment"]["building"] != "new":
        return None
    with _era_lock:
        saved = json.loads(SUBJECT_BUILDS.read_text()) if SUBJECT_BUILDS.exists() else {}
    if blind["key"] in saved and not RECHECK_PHOTOS:
        return saved[blind["key"]]
    try:
        pages = reposts.read(repost_ids)
        urls = reposts.unique_photos(subject_photos(blind), [u for _, s in pages for u in reposts.photo_urls(s)])
        build = photos.subject_build_quality(urls, get_model(timeout=180, temperature=0))
    except Exception as e:
        captured["build_error"] = f"{type(e).__name__}: {e}"
        return None
    if build:
        with _era_lock:
            saved = json.loads(SUBJECT_BUILDS.read_text()) if SUBJECT_BUILDS.exists() else {}
            saved[blind["key"]] = build
            SUBJECT_BUILDS.write_text(json.dumps(saved, ensure_ascii=False, indent=1))
    return build


# The photo inspector's second opinion on each apartment we call modern (photos.subject_finish: majority of 3 looks by
# another model), decided once and reused: {blind key: {"basic", "votes", "findings"}}
INSPECT_FINISH = False  # the user, 16 Dec 2026: removed, it changed no price (learning and tuned re-priced)
SUBJECT_FINISH = DATA / "photo_finish_subjects.json"


def inspected(blind, seen, captured):
    """The photo verdict after the inspector: a modern flat with a low-cost finish is priced as standard."""
    if not INSPECT_FINISH or not seen or seen.level != "modern":
        return seen
    with _era_lock:
        saved = json.loads(SUBJECT_FINISH.read_text()) if SUBJECT_FINISH.exists() else {}
    finish = None if RECHECK_PHOTOS else saved.get(blind["key"])
    if not finish:
        try:
            finish = photos.subject_finish(subject_photos(blind), get_model(timeout=240, name=photos.INSPECTOR_MODEL))
        except Exception as e:
            captured["finish"] = {"error": f"{type(e).__name__}: {e}"}
            return seen
        if not finish:
            captured["finish"] = {"error": "fewer than two looks could be read"}
            return seen
        with _era_lock:
            saved = json.loads(SUBJECT_FINISH.read_text()) if SUBJECT_FINISH.exists() else {}
            saved[blind["key"]] = finish
            SUBJECT_FINISH.write_text(json.dumps(saved, ensure_ascii=False, indent=1))
    captured["finish"] = finish
    level = photos.inspected_level(seen.level, finish)
    if level == seen.level:
        return seen
    return SimpleNamespace(level=level, confidence=seen.confidence,
                           reason=photos.LOW_COST_REASON)


# Where each finished flat stands within its renovation level (photos.subject_place: 3 of 4 looks), decided once and
# reused: {blind key: {"level", "place", "votes", "reason"}}
LEVEL_PLACE = True
SUBJECT_PLACES = DATA / "photo_place_subjects.json"


def place_of(blind, seen, captured):
    """"weak end" or "strong end" of the level the flat is priced at, or None."""
    if not LEVEL_PLACE or not seen or seen.level not in photos.PLACE_LEVELS:
        return None
    with _era_lock:
        saved = json.loads(SUBJECT_PLACES.read_text()) if SUBJECT_PLACES.exists() else {}
    place = None if RECHECK_PHOTOS else saved.get(blind["key"])
    if not place or place["level"] != seen.level:
        try:
            place = photos.subject_place(subject_photos(blind), seen.level, seen.reason,
                                         get_model(timeout=240, name=photos.PLACE_MODEL, thinking=photos.PLACE_THINKING))
        except Exception as e:
            captured["place"] = {"error": f"{type(e).__name__}: {e}"}
            return None
        if not place:
            captured["place"] = {"error": "fewer than three looks could be read"}
            return None
        place = {"level": seen.level, **place}
        with _era_lock:
            saved = json.loads(SUBJECT_PLACES.read_text()) if SUBJECT_PLACES.exists() else {}
            saved[blind["key"]] = place
            SUBJECT_PLACES.write_text(json.dumps(saved, ensure_ascii=False, indent=1))
    captured["place"] = place
    return place["place"]


# The renovation category of each finished flat (photos.subject_category: 3 looks), decided once and reused:
# {blind key: {"looks", "category", "reason"}}. Off with estimate.USE_CATEGORIES.
SUBJECT_CATEGORIES = DATA / "photo_categories_subjects.json"


def category_of(blind, seen, captured):
    """The flat's renovation category from its photos (photos.subject_category), or None."""
    if not E.USE_CATEGORIES or not seen or seen.level not in photos.CATEGORY_LEVELS:
        return None
    with _era_lock:
        saved = json.loads(SUBJECT_CATEGORIES.read_text()) if SUBJECT_CATEGORIES.exists() else {}
    found = None if RECHECK_PHOTOS else saved.get(blind["key"])
    if not found:
        try:
            found = photos.subject_category(subject_photos(blind), seen.level, get_model(
                timeout=240, name=photos.CATEGORY_MODEL, thinking=photos.CATEGORY_THINKING), note=render_note(blind))
        except Exception as e:
            captured["category"] = {"error": f"{type(e).__name__}: {e}"}
            return None
        if not found:
            captured["category"] = {"error": "fewer than two looks could be read"}
            return None
        with _era_lock:
            saved = json.loads(SUBJECT_CATEGORIES.read_text()) if SUBJECT_CATEGORIES.exists() else {}
            saved[blind["key"]] = found
            SUBJECT_CATEGORIES.write_text(json.dumps(saved, ensure_ascii=False, indent=1))
    captured["category"] = found
    return found


# A pre-1921 house's class when built (photos.subject_house_class: 3 looks at ceilings and windows), for old buildings
# of up to estimate.HOUSE_CLASS_MAX_FLOORS floors, decided once and reused: {blind key: {"pre_1921", "build_class",
# "looks", "evidence"}}. The 12 pre-1921 flats graded in the test (data/version_test/pre1921/ours2.json) seed it.
SUBJECT_HOUSE_CLASS = DATA / "photo_house_class_subjects.json"


def house_type_of(blind, captured):
    """An old building's kind as the AI judges it from the flat's facts and description (house_types.py), for the
    user's Stalin rule (tools.STALIN_BETWEEN); None when it is not sure enough, or not an old building."""
    if not tools.STALIN_BETWEEN or blind["apartment"]["building"] != "old":
        return None
    found = house_types.of_subject(blind["key"], facts_text(blind))
    captured["house_type"] = found
    return found["house_type"] if found and found["sure"] in ("high", "medium") and found["house_type"] != "unclear" else None


def house_class_of(blind, captured):
    """The flat's house class from its photos (photos.subject_house_class), or None for other buildings."""
    flat, d = blind["apartment"], blind.get("description") or {}
    urban_id = myhome.URBAN_IDS.get((blind["location"].get("neighbourhood") or "").lower())
    words = dict(tag=flat.get("project_type"), text=" ".join(x for x in (d.get("ka"), d.get("en")) if x))
    if (flat.get("building") != "old" or (flat.get("floors_total") or 99) > E.HOUSE_CLASS_MAX_FLOORS
            or not E.needs_house_class(urban_id, **words)):
        return None
    with _era_lock:
        saved = json.loads(SUBJECT_HOUSE_CLASS.read_text()) if SUBJECT_HOUSE_CLASS.exists() else {}
    found = None if RECHECK_PHOTOS else saved.get(blind["key"])
    if not found:
        try:
            found = photos.subject_house_class(subject_photos(blind), get_model(
                timeout=240, name=photos.CATEGORY_MODEL, thinking=photos.CATEGORY_THINKING))
        except Exception as e:
            captured["house_class"] = {"error": f"{type(e).__name__}: {e}"}
            return None
        if not found:
            captured["house_class"] = {"error": "no photos, or fewer than two looks could be read"}
            return None
        with _era_lock:
            saved = json.loads(SUBJECT_HOUSE_CLASS.read_text()) if SUBJECT_HOUSE_CLASS.exists() else {}
            saved[blind["key"]] = found
            SUBJECT_HOUSE_CLASS.write_text(json.dumps(saved, ensure_ascii=False, indent=1))
    found = {**found, "build_class": E.pre_1921_class(found, urban_id, **words)}  # the words first (estimate.py)
    captured["house_class"] = found
    return found


GRADES = [(5, "✅ Hit"), (10, "🟢 Acceptable"), (15, "🟡 Borderline"), (float("inf"), "🔴 Miss")]

INSTRUCTIONS = """You value Tbilisi apartments for a bank. You get one apartment's facts and description;
prices have been removed on purpose. Listings are often wrong about the street, the number of floors and the
building, so before you price, find out the facts yourself with your research tools:

1. other_listings_of_this_flat: the same flat is usually posted many times by different agents, with different
   addresses and details. Read them for: the street and house number the building is really on, the building's
   number of floors, its complex or project name, the year it was finished, commercial or residential status,
   balcony, and anything unusual (attic, half-basement, yard, view). Decide which listings are this flat (same
   area, floor, rooms and details) and which are other flats.
2. buildings_on_street: the buildings on the street the flat is really on, by number of floors, with the house
   numbers, complex names and build years their listings state. Use it to settle the number of floors, the build
   year and the complex.
3. korter_lookup: a complex name, or "street house-number", for the developer's completion year and class.
Call each of the three at least once, and again when a clue needs checking (a second street or complex name).

Then call estimate_price exactly once:
- neighbourhood: exactly the neighbourhood given. area and floor: as given.
- building: "old" or "new" as given.
- condition: the level from the photos when it is given. Otherwise "new" only for a recent renovation; "old" for
  a lived-in flat or a renovation done years ago (also when the building opened years ago and the flat kept its
  first renovation); "white" for white or green frame; "black" for black frame.
- no_elevator: true only if the building clearly has no lift (an old building of 5 floors or fewer usually has
  none; a lift listed in the features means it has one).
- total_floors: as given, unless the listings of this flat and the street's buildings clearly agree on another
  number.
- building_street: the street the building is really on, when listings of this flat name a specific street
  other than the listed address (agents list flats under a better-known street nearby); else leave it out.
- house_number, complex_name, build_year, legal_status ("residential" or "commercial"), balcony: when a listing
  of this flat or of its building states it and no other listing contradicts it; else leave it out.
- same_flat_listing_ids: the IDs of the listings that are this flat (from other_listings_of_this_flat).
- building_research: a few lines of what you found about the building and the flat (complex and developer, house
  number, real floors, build year, class, view, details from the flat's other listings), with the source of each;
  never a price. An appraiser reads it to choose the comparables most like the flat.
Never invent a fact or a price; the tool does the calculation.

Reply in this form:
FOUND: one line per fact you established, with the listing ID or source it came from.
QUESTIONS: up to 3 specific questions for the owner about what you could not settle, each naming what conflicts
or is missing (e.g. "Listing 26738941 says Datuashvili Street, 34 listings say Kapaneli 5: which street is the
entrance on?"). Never a generic question. Write "none" if everything is settled."""


def grade(error_pct):
    return next(name for limit, name in GRADES if abs(error_pct) <= limit)


def facts_text(a):
    """The apartment as the model sees it: every non-empty fact, the cleaned description, no photos."""
    x = a["apartment"]
    # First line: the one-line summary LangSmith shows in its Inputs column
    lines = [" · ".join(str(v) for v in (
        a["key"], a["location"]["neighbourhood"], f"{x['area_m2']} m²", f"floor {x['floor']}/{x['floors_total']}",
        f"{x['building']} building", x.get("condition")) if v and "None" not in str(v)),
        f"listed {a['posted']}"]
    loc = a["location"]
    lines.append(f"neighbourhood: {loc['neighbourhood']}, district: {loc['district']}, address: {loc['address']}")
    lines += [f"{k}: {v}" for k, v in a["apartment"].items() if v not in (None, "", [])]
    if a["features"]:
        lines.append("features: " + ", ".join(k if v is True else f"{k}: {v}" for k, v in a["features"].items()))
    if a["amenities"]:
        lines.append("furniture and appliances: " + ", ".join(a["amenities"]))
    d = a["description"]
    if d.get("en") or d.get("ka"):
        lines.append("description:\n" + "\n".join(x for x in (d.get("en"), d.get("ka")) if x))
    return "\n".join(lines)


def subject_photos(blind):
    """The saved photos when there are any (they outlive the listing), else the listing's photo links."""
    saved = sorted(p for p in (PHOTO_DIR / blind["key"]).glob("*") if p.suffix in photos.IMAGE_TYPES)
    return [str(p) for p in saved] or blind.get("photos") or []


def render_note(blind):
    """photos.render_note for the flat's description."""
    return photos.render_note(" ".join(str(v or "") for v in (blind.get("description") or {}).values()))


def photo_verdict(blind, model, captured):
    """The apartment's renovation level from its photos: the saved verdict, or a new one that is then saved."""
    hit = None if RECHECK_PHOTOS else SUBJECT_LEVELS.get(blind["key"])
    if hit:
        captured["photo_cached"] = True
        return SimpleNamespace(level=hit["level"], confidence=hit.get("confidence"), reason=hit.get("reason"))
    try:
        seen = assess_condition(subject_photos(blind), model, note=render_note(blind))
    except Exception as e:
        captured["photo_error"] = f"{type(e).__name__}: {e}"
        return None
    if seen:
        SUBJECT_LEVELS.put(blind["key"], seen, str(getattr(model, "model", None) or getattr(model, "model_name", "?")))
        SUBJECT_LEVELS.save()
    captured["photo_cached"] = False
    return seen


def appraiser_brief(blind, seen, era, research_notes, args, category=None):
    """The flat as the AI appraiser sees it (appraiser.py): its facts and cleaned description, the photo readings and
    what the research found. Never a price."""
    lines = [facts_text(blind)]
    if category:
        lines.append(f"renovation from its photos, 0 (structural damage) to 6 (wow): {photos.category_line(category)}")
    elif seen:
        lines.append(f"renovation from its photos: {seen.level} ({seen.reason})")
    if era and blind["apartment"]["building"] == "new":
        lines.append(f"building from its photos: {era['era']}, {era['building_class']} class ({era.get('evidence')})")
    if args.get("complex_name"):
        lines.append(f"complex (from the research): {args['complex_name']}")
    if args.get("description_street"):
        lines.append(f"street the description gives: {args['description_street']}")
    if research_notes and "$" not in research_notes:
        lines.append("what the research found about the building: " + research_notes[:1500])
    return "\n".join(lines)


def complex_name_of(blind, answer):
    """The complex's name from the blind description only (Gemini Flash Lite, cached by listing ID in
    data/building_names.json), passed straight to the tool like the street."""
    import building_names  # scripts/building_names.py
    key = str(answer["id"])
    if key not in building_names.cache:
        text = " ".join(str(v or "") for v in blind["description"].values())
        building_names.extract([(answer["id"], blind["location"].get("address"), text)],
                               get_model(name="google_genai:gemini-3.5-flash-lite", timeout=120))
    return (building_names.cache.get(key) or {}).get("complex_name")


def layout_of(blind, answer):
    """Duplex, whole floor, own lift, from the blind description (scripts/description_facts.layout); {} on an error."""
    import description_facts
    try:
        return description_facts.layout(answer["id"], " ".join(str(v or "") for v in blind["description"].values()))
    except Exception as e:
        print(f"layout not read: {type(e).__name__}", flush=True)
        return {}


def area_parts_of(blind, answer, research):
    """Outdoor m2 inside the listed area and a built extension, from the blind description and the research's notes
    (scripts/description_facts.area_parts); {} on an error."""
    import description_facts
    try:
        return description_facts.area_parts(answer["id"], blind["apartment"]["area_m2"], " ".join(
            str(v or "") for v in blind["description"].values()), research)
    except Exception as e:
        print(f"area parts not read: {type(e).__name__}", flush=True)
        return {}


def basement_of(blind, answer, research):
    """Basement m2 inside the listed area (scripts/description_facts.basement_part); None on an error."""
    import description_facts
    try:
        return description_facts.basement_part(answer["id"], blind["apartment"]["area_m2"], " ".join(
            str(v or "") for v in blind["description"].values()), research).get("basement_m2")
    except Exception as e:
        print(f"basement not read: {type(e).__name__}", flush=True)
        return None


def description_facts_of(blind, answer):
    """What the blind description states (Gemini Flash Lite, cached by listing ID in data/description_facts.json):
    the street the building is on (the tool moves the flat there when it is not the listed street) and whether
    the flat is itself an attic floor or a half-basement."""
    import description_facts  # scripts/description_facts.py
    key = str(answer["id"])
    if key not in description_facts.cache:
        text = " ".join(str(v or "") for v in blind["description"].values())
        description_facts.extract([(answer["id"], text)], get_model(name="google_genai:gemini-3.5-flash-lite", timeout=120))
    return description_facts.cache.get(key) or {}


def corrected(blind, answer):
    """(blind, corrections): the facts with the description's value wherever it contradicts the listing's fields or
    they give none (listing_facts.py; the user, 11 Dec 2026: "the description is always more correct")."""
    from apartment_estimator import listing_facts
    text = "\n".join(v for v in (blind["description"].get("en"), blind["description"].get("ka")) if v)
    if not text.strip():
        return blind, []
    x, loc = blind["apartment"], blind["location"]
    listed = {"neighbourhood": loc["neighbourhood"], "area": x.get("area_m2"), "floor": x.get("floor"),
              "total_floors": x.get("floors_total"), "building": x.get("building"), "rooms": x.get("rooms"),
              "bedrooms": x.get("bedrooms")}
    fixed, changes = listing_facts.reconcile(listed, listing_facts.read([(answer["id"], text)])[answer["id"]], text)
    if not changes:
        return blind, []
    out = copy.deepcopy(blind)
    if fixed["neighbourhood"] != listed["neighbourhood"]:
        out["location"]["neighbourhood"] = fixed["neighbourhood"].capitalize()
        out["location"]["district"] = listing_facts.DISTRICT.get(fixed["neighbourhood"], loc.get("district"))
    out["apartment"].update(area_m2=fixed["area"], floor=fixed["floor"], floors_total=fixed["total_floors"],
                            building=fixed["building"], rooms=fixed["rooms"], bedrooms=fixed["bedrooms"])
    return out, changes


FIRST_FLOOR_PHOTOS = DATA / "photo_first_floor_subjects.json"  # each first-floor apartment's photo check, by key


def first_floor_of(blind, answer, model):
    """On a first floor, its kind (estimate.first_floor_kind) from the blind description (Gemini Flash Lite, cached
    by listing ID in data/first_floor_facts.json) and the photos (checked once, kept by key)."""
    if blind["apartment"].get("floor") != 1:
        return None
    import measure_first_floor  # scripts/measure_first_floor.py
    key = str(answer["id"])
    if key not in measure_first_floor.cache:
        measure_first_floor.classify([{"id": answer["id"], "text": " ".join(str(v or "") for v in blind["description"].values())}])
    seen = json.loads(FIRST_FLOOR_PHOTOS.read_text()) if FIRST_FLOOR_PHOTOS.exists() else {}
    if blind["key"] not in seen:
        try:
            view = photos.assess_first_floor(subject_photos(blind), model)
        except Exception:
            view = None
        if view:
            seen[blind["key"]] = view.model_dump()
            FIRST_FLOOR_PHOTOS.write_text(json.dumps(seen, ensure_ascii=False, indent=1))
    building = {"new": "new", "old": "old"}.get(str(blind["apartment"].get("building") or "").lower())
    if building == "new" and "windows" not in seen.get(blind["key"], {"windows": None}):
        try:
            windows = photos.assess_windows(subject_photos(blind), get_model(timeout=120, temperature=0, name=LITE_MODEL))
        except Exception:
            windows = None
        if windows:
            seen[blind["key"]]["windows"] = windows.model_dump()
            FIRST_FLOOR_PHOTOS.write_text(json.dumps(seen, ensure_ascii=False, indent=1))
    return first_floor_kind(measure_first_floor.cache.get(key), seen.get(blind["key"]), building)


def section(text, name):
    """The lines of the reply's FOUND: or QUESTIONS: part."""
    lines, on = [], False
    for line in (text or "").splitlines():
        head = line.strip().lstrip("*#").strip().upper()
        if head.startswith(("FOUND", "QUESTIONS")):
            on = head.startswith(name)
            rest = line.split(":", 1)[1].strip(" *") if ":" in line else ""
            if on and rest:
                lines.append(rest)
            continue
        if on and line.strip():
            lines.append(line.strip().lstrip("-•*0123456789. ").strip())
    return [x for x in lines if x]


def run_one(blind, answer, model):
    lite = get_model(timeout=240, name=LITE_MODEL)  # photo checks on Flash Lite (the user, 16 Dec 2026)
    own_ids = [answer["id"], *answer.get("duplicate_listings", [])]
    captured = {}
    started = time.time()
    # The description's facts where the listing's fields contradict them; the flat's other listings are still
    # looked up by the listed fields (that is how its reposts were posted)
    listed_blind = blind
    blind, corrections = corrected(blind, answer)
    captured["corrections"] = corrections
    # The renovation level comes from the photos (photos only: no text, no site label), decided once per apartment
    # and then reused. Only when they show no interior does the model choose it from the text.
    seen = inspected(blind, photo_verdict(blind, lite, captured), captured)  # Flash Lite, 16 Dec 2026
    photo_level = seen.level if seen and seen.level != "unclear" else None
    category = category_of(blind, seen, captured)
    if category and E.grade_level(category.get("looks")):  # the grades decide the label (the user, 16 Dec 2026)
        photo_level = E.grade_level(category["looks"])
    house = house_class_of(blind, captured)
    house_type = house_type_of(blind, captured)
    renovation_place = None if category else place_of(blind, seen, captured)
    first_floor = first_floor_of(blind, answer, lite)

    loc, flat = blind["location"], blind["apartment"]
    research_calls = captured.setdefault("research", [])

    # Research (research.py): the crawl and korter, every price removed. The model never sees the listing IDs
    # of the apartment's own listings as such: they are added to the exclusions here.
    @tool
    def other_listings_of_this_flat() -> str:
        """Every listing in the market crawl that may be this flat (same district and floor, about the same m2):
        those on its listed street summed up, with their distinct texts (most informative first), and the closest
        ones on other streets. No prices."""
        research_calls.append("other_listings")
        ll, lf = listed_blind["location"], listed_blind["apartment"]
        return json.dumps(research.other_listings(
            ll.get("district"), lf["area_m2"], lf["floor"], urban_id=myhome.URBAN_IDS.get((ll["neighbourhood"] or "").lower()),
            street_id=ll.get("street_id"), rooms=lf.get("rooms")), ensure_ascii=False)

    @tool
    def buildings_on_street(street: str) -> str:
        """The buildings on a street (Georgian or English name) in the flat's district, by neighbourhood and number
        of floors: listings, old or new, the house numbers, complex names and build years their listings state."""
        research_calls.append(f"street:{street}")
        return json.dumps(research.street_buildings(street, loc.get("district")), ensure_ascii=False)

    @tool
    def korter_lookup(query: str) -> str:
        """korter.ge's residential complexes matching a complex name, or a street with a house number ("Datuashvili
        5"): name, address, developer, class, completion year, status."""
        research_calls.append(f"korter:{query}")
        return json.dumps(research.korter(query), ensure_ascii=False) or "[]"

    @tool(response_format="content_and_artifact")
    def estimate_apartment(neighbourhood: str, area: float, floor: int, total_floors: int, building: str,
                           condition: str, no_elevator: bool = False, building_street: str | None = None,
                           house_number: str | None = None, complex_name: str | None = None,
                           build_year: int | None = None, legal_status: str | None = None,
                           balcony: bool | None = None, building_research: str | None = None,
                           same_flat_listing_ids: list[int] | None = None) -> tuple[str, dict]:
        """Estimate a Tbilisi apartment's bank-appraisal value from live myhome.ge listings nearby.
        building: "old" or "new". condition: the level from the photos when given, else "new", "old",
        "white" or "black". total_floors: the building's real number of floors. building_street: the street the
        building is really on, when the research puts it on another street than the listed address. house_number,
        complex_name, build_year, legal_status ("residential" or "commercial"), balcony: as the research found
        them. building_research: what the research found about the building and the flat, in a few lines (the
        complex and developer, house number, real floors, build year, details from the flat's other listings), never
        a price. same_flat_listing_ids: listings that are this flat (kept out of the comparables)."""
        # Rooms, bedrooms and the listed street straight from the facts, like the photo level; the research's
        # street and complex in place of the description's when it found them
        stated = description_facts_of(blind, answer)
        plan = layout_of(blind, answer)
        parts = area_parts_of(blind, answer, building_research)
        basement_m2 = basement_of(blind, answer, building_research)
        if corrections:  # the description's facts, whatever the agent passes
            neighbourhood, area, floor = loc["neighbourhood"], flat["area_m2"], flat["floor"]
            building = flat.get("building") or building
            if any(c.startswith("total_floors") for c in corrections):
                total_floors = flat["floors_total"]
        args = dict(neighbourhood=neighbourhood, area=area, floor=floor, total_floors=total_floors,
                    building=building, condition=photo_level or condition, no_elevator=no_elevator,
                    rooms=flat.get("rooms"), bedrooms=flat.get("bedrooms"),
                    street=loc.get("address"), street_id=loc.get("street_id"),
                    complex_name=complex_name or complex_name_of(blind, answer),
                    description_street=building_street or stated.get("street"), attic=bool(stated.get("attic")),
                    half_basement=bool(stated.get("half_basement")), first_floor=first_floor,
                    duplex=bool(plan.get("duplex")), outdoor_m2=parts.get("outdoor_m2"), basement_m2=basement_m2,
                    extension=bool(parts.get("extension")),
                    exclusive_floor=bool(plan.get("whole_floor") or plan.get("private_lift")),
                    photo_confidence=(seen.confidence if photo_level else "none") if seen else None,
                    renovation_place=renovation_place,
                    renovation_looks=category["looks"] if category else None,
                    house_class=house["build_class"] if house else None,
                    house_type=house_type,
                    build_year=build_year, legal_status=legal_status if legal_status in ("residential", "commercial") else None,
                    balcony=balcony, house_number=house_number)
        same = [int(i) for i in same_flat_listing_ids or [] if str(i).isdigit()]
        era = building_era_of(blind, [i for i in dict.fromkeys(own_ids[1:] + same) if i != answer["id"]], captured)
        if era and building == "new":
            args |= {"building_era": era["era"] if era["era"] != "unclear" else None,
                     "building_class": era["building_class"] if era["building_class"] != "unclear" else None}
        captured["era"] = era
        if POOR_BUILD and building == "new":
            build = build_quality_of(blind, [i for i in dict.fromkeys(own_ids[1:] + same) if i != answer["id"]], captured)
            captured["build"] = build
            if build and build["poor"]:
                args["poor_build"] = True
        brief = appraiser_brief(blind, seen, era, building_research, args, category)
        content, artifact = estimate_price.func(**args, appraiser_brief=brief,
                                                exclude_listing_ids=list(dict.fromkeys(own_ids + same)))
        captured.update(args=args, result=artifact, summary=content, same_flat=same)
        return content, artifact

    estimate_apartment.name = "estimate_price"
    agent = create_agent(model, tools=[other_listings_of_this_flat, buildings_on_street, korter_lookup,
                                       estimate_apartment], system_prompt=INSTRUCTIONS)
    note = (f"\n\nThe renovation level was decided from the photos: {photo_level}. Pass condition="
            f"\"{photo_level}\"." if photo_level else "")
    if corrections:
        note = ("\n\nThe description contradicts the listing's fields; its facts are used above (the description "
                "wins): " + "; ".join(corrections) + "." + note)
    reply = agent.invoke(
        {"messages": [{"role": "user", "content": facts_text(blind) + note}]},
        config={"run_name": f"blind {blind['key']}", "tags": ["blind-test"],
                "metadata": {"blind_key": blind["key"], "neighbourhood": blind["location"]["neighbourhood"]}},
    )
    r = captured.get("result") or {}
    bank = (answer.get("bank") or {}).get("usd")
    out = {
        "key": blind["key"], "listing_id": answer["id"], "url": answer["url"],
        "neighbourhood": blind["location"]["neighbourhood"], "area_m2": blind["apartment"]["area_m2"],
        "building": blind["apartment"]["building"], "bank_basis": (answer.get("bank") or {}).get("basis"),
        "inputs": captured.get("args"), "corrections": captured.get("corrections"),
        "model_reply": reply["messages"][-1].text,
        "found": section(reply["messages"][-1].text, "FOUND"),
        "questions": [q for q in section(reply["messages"][-1].text, "QUESTIONS") if q.lower().strip(" .") != "none"],
        "research": captured.get("research"), "same_flat_listings": captured.get("same_flat"),
        "photo_level": seen.level if seen else None, "photo_confidence": seen.confidence if seen else None,
        "photo_reason": seen.reason if seen else captured.get("photo_error"),
        "photo_cached": captured.get("photo_cached"), "finish": captured.get("finish"), "place": captured.get("place"),
        "category": captured.get("category"),
        "house_type": captured.get("house_type"), "stalin_between": r.get("stalin_between"),
        "house_class": captured.get("house_class"), "house_class_factor": (r.get("house_class") or {}).get("factor"),
        "building_era": (captured.get("era") or {}).get("era"), "building_class": (captured.get("era") or {}).get("building_class"),
        "era_evidence": (captured.get("era") or {}).get("evidence") or captured.get("era_error"),
        "era_votes": (captured.get("era") or {}).get("votes"), "building_factor": r.get("building"),
        "build_quality": captured.get("build") or captured.get("build_error"), "poor_build": r.get("poor_build"),
        "appraiser": r.get("appraiser") or r.get("appraiser_error"),
        "estimate": r.get("bank_appraisal"), "range": r.get("bank_appraisal_range"),
        "comparables": r.get("comparables_used"), "confidence": r.get("confidence"),
        "confidence_problems": [p["code"] for p in r.get("confidence_problems") or []],
        "neighbourhood_level_usd_m2": r.get("neighbourhood_level_usd_m2"), "street_level": r.get("street_level"),
        "complex": r.get("complex"), "street_from_description": r.get("street_from_description"),
        "building_from_complex": r.get("building_from_complex"), "attic": (captured.get("args") or {}).get("attic"),
        "half_basement": (captured.get("args") or {}).get("half_basement"),
        "duplex": (captured.get("args") or {}).get("duplex"),
        "outdoor_m2": (captured.get("args") or {}).get("outdoor_m2"),
        "basement_m2": (captured.get("args") or {}).get("basement_m2"),
        "extension": (captured.get("args") or {}).get("extension"),
        "exclusive_floor": (captured.get("args") or {}).get("exclusive_floor"),
        "first_floor": (captured.get("args") or {}).get("first_floor"),
        "listings_read": r.get("listings_read"), "bank_usd": bank,
        "reposts_removed": [x for x in r.get("excluded", [])
                            if x["reason"].startswith(("repost", "the subject's own"))],
        "comparable_list": [c for c in r.get("comparables", []) if not c.get("outlier")],
        "seconds": round(time.time() - started),
        "failed": None if r.get("ok") else (r.get("reason") or captured.get("summary") or "the tool was not called"),
    }
    if out["estimate"] and bank:
        out["error_pct"] = round((out["estimate"] / bank - 1) * 100, 1)
        out["grade"] = grade(out["error_pct"])
        lo, hi = out["range"] or (None, None)
        out["bank_in_range"] = bool(lo and hi and lo <= bank <= hi)
    return out

from concurrent.futures import ThreadPoolExecutor
from dataclasses import replace
from functools import lru_cache
import json
import re
from pathlib import Path

from langchain.tools import tool

from apartment_estimator import myhome
from apartment_estimator.model import LITE_MODEL, get_model
from apartment_estimator import appraiser, complexes, nearby, photos, street_peers, streets
from apartment_estimator.photos import assess_condition
from apartment_estimator import estimate as E
from apartment_estimator.estimate import (kind_factor, text_first_floor_kind, ATTIC_FACTOR, BANK_BAND, HALF_BASEMENT_FACTOR, OLD_ERAS, RENOVATION_USD_M2, Subject,
                                          estimate, why_not_comparable)

BUILDING = {1: "old building", 2: "new building", 3: "under construction"}
CONDITION_NAMES = {1: "newly renovated", 2: "old renovated", 3: "renovation in progress", 4: "repairing",
                   5: "white frame", 6: "black frame", 7: "green frame"}


@lru_cache
def first_floor_facts():
    """What each first-floor listing's text says (scripts/measure_first_floor.py), by listing ID."""
    path = Path(__file__).resolve().parents[2] / "data" / "first_floor_facts.json"
    return json.loads(path.read_text()) if path.exists() else {}


def label_first_floors(listings):
    """Mark the first floors whose text calls them a half-basement or an Italian yard (from the saved reading)."""
    facts = first_floor_facts()
    for x in listings:
        if x.get("floor") == 1:
            x["first_floor_kind"] = text_first_floor_kind(facts.get(str(x.get("id"))))


@lru_cache  # one client per run: its cache keeps listing pages already read
def client():
    return myhome.Client()


@lru_cache
def vision_model():
    # 16 Dec 2026 (the user): on Flash Lite; a 99-flat learning test found its answers no worse than a second 3.8 Flash run
    return get_model(timeout=90, name=LITE_MODEL)


# The 3.1 Pro photo inspector: off (the user, 16 Dec 2026). With the grader mix setting the renovation $, its "modern ->
# standard" changed no price on the learning and tuned flats, and it was a third of the cost of a flat.
INSPECTOR = False


@lru_cache
def inspector_model():
    return get_model(timeout=240, name=photos.INSPECTOR_MODEL)


@lru_cache
def place_model():
    return get_model(timeout=240, name=photos.PLACE_MODEL, thinking=photos.PLACE_THINKING)


@lru_cache
def category_model():
    return get_model(timeout=240, name=photos.CATEGORY_MODEL, thinking=photos.CATEGORY_THINKING)


# Ask myhome only for the flat's building type (old or new): otherwise the two share each condition's 2 pages
# (16 Dec 2026, new_132 in Mukhiani: 128 of 201 ads fetched were new buildings, 6 renovated old flats kept)
SEARCH_BY_BUILDING = True
# The user's rule (17 Dec 2026): "stalin era buildings should be priced between old built soviet and new built
# buildings - the should be in between - no matter what i know that is right". A flat the AI judges to be in a
# Stalin-era block (house_types.of_subject, passed in as house_type) is priced as an old building and as a new one,
# each from its own ads, and placed this share of the way (in logs) from the first to the second: 0.5 = halfway.
# Decided by the user, not by a test: on the bank-valued Stalin flats it was not measured before it went in.
STALIN_BETWEEN = 0.5


def search_for(urban_id, area, status):
    """The neighbourhood's ads of one building status around the flat's size (and the smaller ones for a big flat)."""
    listings, source = search_ads(urban_id, area * (1 - E.AREA_RANGE), area * (1 + E.AREA_RANGE), status)
    low = E.area_window(area)[0]
    if low < area * (1 - E.AREA_RANGE):
        seen = {x["id"] for x in listings}
        listings += [x for x in search_ads(urban_id, low, area * (1 - E.AREA_RANGE), status)[0] if x["id"] not in seen]
    label_first_floors(listings)
    return listings, source


def stalin_between(subject, old_result):
    """{"factor", "old_bank", "new_bank", ...}: how far the old-building quote moves toward the same flat priced as a
    new building; None when the new buildings give no price."""
    listings, _ = search_for(subject.urban_id, subject.area, 2)
    new = estimate(listings, replace(subject, building="new", house_class=None))
    if not new.get("ok"):
        return None
    k = (new["bank_appraisal"] / old_result["bank_appraisal"]) ** STALIN_BETWEEN
    return {"factor": round(k, 4), "share": STALIN_BETWEEN, "old_bank": old_result["bank_appraisal"],
            "new_bank": new["bank_appraisal"], "new_level_usd_m2": new["asking_level_usd_m2"],
            "new_comparables": new["comparables_used"]}

# Nudge the level toward the ads around the flat (nearby.py; the user, 16 Dec 2026: "Build it")
NEARBY = True

# The main search on the local copy of the market too (nearby.search), whatever its age; live myhome only when there is
# no copy (the user, 16 Dec 2026: "yes"; the 3-day limit removed 17 Dec 2026)
LOCAL_SEARCH = True


def search_ads(urban_id, area_from, area_to, status_id=None):
    """(ads, "local copy of <date>" or "live myhome")."""
    if LOCAL_SEARCH:
        got = nearby.search(urban_id, area_from, area_to, status_id, conditions=set(myhome.CONDITIONS))
        if got is not None:
            return got, f"local copy of {nearby.local_copy()[0]}"
    return client().search(urban_id, area_from, area_to, status_id=status_id), "live myhome"

# Price a flat where myhome files its street, not where its ad says (streets.street_home; the user, 16 Dec 2026)
STREET_HOME = True


# The AI appraiser (appraiser.py): picks the comparables most like the flat and adjusts them; its figure is blended
# with the comparables' median. Runs when the caller gives the flat's brief (appraiser_brief).
APPRAISER = True


@lru_cache
def appraiser_model():
    return get_model(timeout=240, temperature=0)


def apply_appraiser(result, found):
    """Blend the appraiser's figure into the result, as measured: the quote's level (median x street or complex
    factor) and the appraiser's level, in logs, weight appraiser.BLEND_WEIGHT. Every money figure moves with it."""
    old = result["asking_level_usd_m2"]
    new = appraiser.blended_level(old, found["usd_m2"])
    k = new / old
    result["appraiser"] = {**found, "level_before": old, "factor": round(k, 4)}
    return rescale(result, k)


def rescale(result, k):
    """Multiply the quote's level and every money figure by k."""
    result["asking_level_usd_m2"] = round(result["asking_level_usd_m2"] * k)
    for key in ("bank_appraisal",):
        result[key] = round(result[key] * k, -3)
    result["bank_appraisal_range"] = [round(result["bank_appraisal"] * (1 - BANK_BAND), -2),
                                      round(result["bank_appraisal"] * (1 + BANK_BAND), -2)]
    for key in ("likely_sale", "liquidation"):
        result[key] = [round(x * k, -3) for x in result[key]]
    return result


# The poor-build cut is off (the user, 16 Dec 2026: it made the learning flats less accurate (data/version_test/audit): 2 flats 7.2 -> 2.0%).
POOR_BUILD_CUT = False


def poor_build_factor(listings, subject, result):
    """A poor-quality new building (from its photos, mostly built 2000-2012) sells between Soviet blocks and proper
    new buildings (the user, 12 Dec 2026): the factor that moves the quote halfway, in logs, to the same flat priced
    from old buildings. Never above 1; None when the old buildings give no price."""
    soviet = estimate([dict(x) for x in listings],
                      replace(subject, building="old", building_era=None, building_class=None))
    if not soviet.get("ok") or soviet["ads_far_apart"]:  # none, or the few there disagree too much to give a level
        return None
    return min(1.0, (soviet["asking_level_usd_m2"] / result["asking_level_usd_m2"]) ** 0.5)


@lru_cache
def comparable_model():
    return get_model(name=photos.COMPARABLE_MODEL, timeout=60)


@lru_cache
def level_cache():
    return photos.LevelCache()


@lru_cache
def era_cache():
    return photos.EraCache()


# Renovation level of each comparable from its photos (Flash Lite, cached). Off: the site's labels price
# comparables as well. Blind test, 10 Dec 2026, same 65 apartments and comparables, median error: site labels
# 8.7%, photo levels 9.5% (room-state prompt) and 8.5% (photos.COMPARABLE_PROMPT). Sellers price by the
# label they give, so photos add little. The apartment being valued is still judged from its photos (Flash).
CHECK_COMPARABLE_PHOTOS = False


def photo_line(listing, text=None):
    """The renovation level from the listing's photos, as a line for the AI to read. text: the ad's description, for
    photos.render_note."""
    urls = [i.get("large") for i in listing.get("images") or [] if isinstance(i, dict) and i.get("large")]
    note = photos.render_note(text)
    try:
        seen = assess_condition(urls, vision_model(), note=note)
    except Exception as e:
        return f"renovation level from the photos: could not be read ({type(e).__name__})"
    if not seen:
        return "renovation level from the photos: no photos"
    level, reason = seen.level, seen.reason
    if INSPECTOR and level == "modern":  # the photo inspector's second opinion (photos.subject_finish)
        try:
            finish = photos.subject_finish(urls, inspector_model())
        except Exception:
            finish = None
        if photos.inspected_level(level, finish) != level:
            level, reason = "standard", photos.LOW_COST_REASON
    if E.USE_CATEGORIES:  # the user's categories (photos.subject_category); without an answer, the old way below
        try:
            found = photos.subject_category(urls, level, category_model(), note=note)
        except Exception:
            found = None
        if found:
            level = E.grade_level(found["looks"]) or level  # the grades decide the label (the user, 16 Dec 2026)
            return (f"renovation level from the photos: {level} ({seen.confidence} confidence)\n"
                    f"renovation category from the photos: {photos.category_line(found)}\n"
                    f"renovation_looks: {found['looks']}")
    try:  # where it stands within the level (photos.subject_place)
        place = (photos.subject_place(urls, level, reason, place_model()) or {}).get("place")
    except Exception:
        place = None
    return (f"renovation level from the photos: {level} ({seen.confidence} confidence): {reason}"
            + (f"\nrenovation_place: {place}" if place else ""))


def house_class_of(listing, urban_id, text):
    """A pre-1921 house's class (the ad's words first, then its photos: estimate.pre_1921_class), as lines for the AI."""
    tag = E.PROJECT_TYPE_IDS.get(listing.get("project_type_id"))
    if not E.needs_house_class(urban_id, tag, text):
        return "pre-1921 house class: not asked (the ad names a Soviet project, or it is outside the historic centre)"
    urls = [i.get("large") for i in listing.get("images") or [] if isinstance(i, dict) and i.get("large")]
    try:
        found = photos.subject_house_class(urls, category_model())
        if found:
            found = {**found, "build_class": E.pre_1921_class(found, urban_id, tag, text)}
        return photos.house_class_line(found)
    except Exception as e:
        return f"pre-1921 house class from the photos: could not be read ({type(e).__name__})"


# The AI calls this first when it gets a myhome.ge link: it reads the facts it needs for estimate_price.
@tool
def read_listing(link: str) -> str:
    """Read a myhome.ge listing (a link or its ID) and return its facts: price, m2, floor, building type,
    condition, neighbourhood and street IDs, the seller's description. Use it when the person sends a link."""
    try:
        s = client().listing(link)
    except Exception as e:
        return f"Could not read the listing: {e}"
    usd = (s.get("price") or {}).get("2") or {}
    years = {k: v for k, v in s.items() if "year" in k and v}
    # Where the description contradicts the site's fields, the description wins (listing_facts.py)
    from apartment_estimator import listing_facts
    listed = {"neighbourhood": s.get("urban_name"), "area": s.get("area"), "floor": s.get("floor"),
              "total_floors": s.get("total_floors"), "building": {1: "old", 2: "new"}.get(s.get("status_id")),
              "rooms": s.get("room_type_id"), "bedrooms": s.get("bedroom_type_id")}
    text = re.sub(r"<[^>]+>", " ", s.get("comment") or "")
    try:
        fixed, corrections = listing_facts.reconcile(listed, listing_facts.read([(s.get("id"), text)])[s.get("id")], text)
    except Exception as e:
        fixed, corrections = listed, []
    urban = (fixed["neighbourhood"] or "").lower()
    building = f"{fixed['building']} building" if fixed["building"] else BUILDING.get(s.get("status_id"), "unknown")
    lines = [
        f"listing_id: {s.get('id')}",
        f"price: ${usd.get('price_total')} (${usd.get('price_square')}/m2)",
        f"area: {fixed['area']} m2, rooms: {fixed['rooms']}, bedrooms: {fixed['bedrooms']}",
        f"floor: {fixed['floor']}/{fixed['total_floors']}",
        f"building: {building}",
        f"condition (from the site, often wrong): {CONDITION_NAMES.get(s.get('condition_id'), 'not given')}",
        photo_line(s, text),
        *([house_class_of(s, myhome.URBAN_IDS.get(urban, s.get("urban_id")), text)]
          if fixed["building"] == "old" and (fixed["total_floors"] or 99) <= E.HOUSE_CLASS_MAX_FLOORS else []),
        f"neighbourhood: {fixed['neighbourhood']} (urban_id {myhome.URBAN_IDS.get(urban, s.get('urban_id'))}), "
        f"district: {listing_facts.DISTRICT.get(urban, s.get('district_name')) if corrections else s.get('district_name')}",
        *([f"corrected from the description (it wins over the site's fields; the facts above already use it): "
           + "; ".join(corrections)] if corrections else []),
        f"street_id: {s.get('street_id')}, address: {s.get('address')}",
        *(f"{k}: {v}" for k, v in years.items()),
        f"description: {(s.get('comment') or '').replace('<br />', ' ')[:1500]}",
    ]
    return "\n".join(lines)


# The AI picks the apartment's facts; code finds the comparables and does every calculation.
def save_owner_facts(urban_id, street_id, street, total_floors, build_year, legal_status, balcony, house_number=None):
    """Each quote with facts from the owner dates a building: kept in data/owner_facts.jsonl, so the comparables'
    buildings can be dated as quotes come in. Building facts only, nothing about the person."""
    if not (build_year or legal_status or balcony is not None):
        return
    from datetime import date
    path = Path(__file__).resolve().parents[2] / "data" / "owner_facts.jsonl"
    with open(path, "a") as f:
        f.write(json.dumps({"date": date.today().isoformat(), "urban_id": urban_id, "street_id": street_id,
                            "street": street, "house_number": house_number, "total_floors": total_floors,
                            "build_year": build_year,
                            "legal_status": legal_status, "balcony": balcony}, ensure_ascii=False) + "\n")


# The AI gets a short summary to write its answer from; the full result (every comparable, every excluded
# listing and why) goes to the calling code as the artifact, so nothing is retyped by the AI.
@tool(response_format="content_and_artifact")
def estimate_price(neighbourhood: str, area: float, floor: int, total_floors: int, building: str,
                   condition: str, no_elevator: bool = False, rooms: int | None = None,
                   bedrooms: int | None = None, street: str | None = None, street_id: int | None = None,
                   complex_name: str | None = None, description_street: str | None = None,
                   attic: bool = False, half_basement: bool = False, duplex: bool = False,
                   exclusive_floor: bool = False, outdoor_m2: float | None = None, basement_m2: float | None = None,
                   extension: bool = False,
                   first_floor: str | None = None,
                   photo_confidence: str | None = None, renovation_place: str | None = None,
                   renovation_looks: list[int] | None = None, build_year: int | None = None,
                   legal_status: str | None = None, balcony: bool | None = None, house_number: str | None = None,
                   building_era: str | None = None, building_class: str | None = None,
                   house_class: str | None = None, house_type: str | None = None,
                   poor_build: bool = False, appraiser_brief: str | None = None, appraiser_photos: list[str] | None = None,
                   exclude_listing_ids: list[int] | None = None) -> tuple[str, dict]:
    """Estimate a Tbilisi apartment's price from live myhome.ge listings nearby.
    neighbourhood: the urban_id from read_listing, or a name such as "Vake", "Nutsubidze plateau", "Chugureti".
    building: "old" or "new". condition: "new" (renovated recently), "old" (lived-in or renovated years ago,
    including a renovation done when the building opened years ago), "white" or "black" (frame).
    no_elevator: true if the building has no lift. rooms and bedrooms: as read_listing gives them (rooms
    includes the living room; 1 room is a studio); leave out if unknown. street: the street from the address
    (e.g. "ა. იოსელიანის ქ." or "Abashidze Street"), for the street's price level against its neighbourhood.
    complex_name: the residential complex's own name if the description or the owner names one (e.g. "Lisi
    Veranda", "Axis Chavchavadze"), not the developer alone; leave out if none.
    description_street: with a link, the street the description says the building is on (not a street it is
    near or minutes from), as written; agents sometimes list a flat under a better-known street nearby, and the
    description decides. Leave out if the description names no street.
    attic: true only if the flat itself is an attic (mansard) floor, e.g. "attic-type apartment", sloped
    ceilings; not for a flat that comes with extra attic space or a storage attic.
    duplex: true if the flat has two or more levels joined inside. exclusive_floor: true only if the flat takes up
    the whole floor of its building or has its own private lift; being called a penthouse is not enough.
    outdoor_m2: the m2 of its own terrace, veranda and balconies, only when they are inside the given area.
    basement_m2: the m2 of its own basement, cellar or storeroom, only when the text says they are inside the given
    area (living area + basement = total); not for one that comes on top of it or is shared.
    extension: true only if part of its area was added later by an extension built onto the building.
    half_basement: true only if the flat itself is partly below street level (half-basement, semi-basement,
    "lower first floor"); not for a flat with a basement storeroom, nor for a raised ("high") first floor.
    first_floor: on a first floor, what kind it is, from the description and photos: "italian_yard" (an old
    courtyard house), "run_down_yard" (the same with two or more of the low-quality signs below), "dark" (little daylight: windows onto a wall, a narrow yard or a building close by),
    "own_garden" (its own yard, garden or terrace), "low_quality" (an old building with two or more of: small
    windows, bars, a low ceiling, cheap or worn finishes, a worn entrance; a new building with small windows), or
    else the daylight the photos show, "bright" or "normal";
    leave out when none of these is clear.
    photo_confidence: the confidence the photo check gave for the renovation level (high, medium or low), or
    "none" when the photos show no interior; leave out if the photos were not checked.
    renovation_place: "weak end" or "strong end" of its renovation level, only as read_listing gives it; else leave out.
    renovation_looks: the category numbers (0-6) exactly as read_listing gives them, e.g. [4, 4, 5]; else leave out.
    build_year, legal_status ("residential" or "commercial") and balcony (true/false): only as the owner or the
    description states them, else leave out. Saved with the quote; commercial status lowers the confidence; no
    balcony (balcony=false) lowers the price of a new-building flat above the first floor (x0.95).
    house_number: the building's number on its street, as the owner gives it; saved with those facts.
    building_era ("before 2000", "2000-2012", "2013-2019", "2020 or later") and building_class ("economy",
    "comfort", "business", "premium"): a new building's, from the photos of the flat and its reposts
    (photos.subject_era); leave out if not judged. An older or economy building is priced below the
    neighbourhood's mix, and one from 2000-2012 or before is compared with comparables of its own era.
    house_class: "high" or "low", only as read_listing gives it for a pre-1921 house (its class when built, from
    ceilings and windows); else leave out. A low-class house is priced below the old ads around it (estimate.HOUSE_CLASS_CUT).
    poor_build: true when a new building's photos show a poor-quality build (photos.subject_build_quality): the flat
    is priced halfway between old (Soviet) buildings and new ones.
    appraiser_brief: the flat as an appraiser should see it (facts, description, photo readings, what the research
    found about the building), never its price: the AI appraiser then picks the comparables most like it and its
    figure is blended in. appraiser_photos: the flat's photo links, to show it the photos too.
    street_id and exclude_listing_ids: from read_listing, so the apartment's own listing (and its reposts) are
    not used as comparables."""
    if legal_status not in (None, "residential", "commercial"):
        return "legal_status must be residential or commercial (or left out).", {}
    if building not in ("old", "new") or condition not in RENOVATION_USD_M2:
        return f"building must be old or new; condition one of: {', '.join(RENOVATION_USD_M2)}.", {}
    try:
        urban_id = int(neighbourhood)
    except ValueError:
        urban_id = myhome.URBAN_IDS.get(neighbourhood.strip().lower())
        if urban_id is None:
            return f"Unknown neighbourhood {neighbourhood!r}. Known: {', '.join(myhome.URBAN_IDS)}", {}
    street_id = street_id or streets.find_street(urban_id, street)  # myhome's spelling or ss.ge's (streets.match)
    moved = streets.stated_street(urban_id, street_id, street, description_street) if description_street else None
    listed_urban = urban_id
    if moved:  # the description's street, in the neighbourhood myhome files it under
        urban_id, street_id = moved
    # The street decides the neighbourhood (the user, 16 Dec 2026; streets.street_home): priced where myhome files
    # the flat's street when the listed neighbourhood holds none of its ads (apt_176, apt_162)
    home = None if moved or not STREET_HOME else streets.street_home(urban_id, street)
    if home:
        urban_id, street_id = home[0], home[1]
    # A complex in the directory is a new building (it holds only complexes named in new-building listings):
    # apt_083 was listed as an old building, its description names the Archi Alley complex
    made_new = building == "old" and bool(complex_name) and complexes.find(complex_name) is not None
    if made_new:
        building = "new"
    subject = Subject(area=area, floor=floor, total_floors=total_floors, building=building,
                      condition=condition, no_elevator=no_elevator, rooms=rooms, bedrooms=bedrooms,
                      street_id=street_id, urban_id=urban_id,
                      complex_name=complex_name, attic=attic, half_basement=half_basement,
                      duplex=duplex, exclusive_floor=exclusive_floor, outdoor_m2=outdoor_m2, basement_m2=basement_m2,
                      extension=extension,
                      first_floor=first_floor if floor == 1 else None, photo_confidence=photo_confidence,
                      renovation_place=renovation_place if renovation_place in ("weak end", "strong end") else None,
                      renovation_looks=renovation_looks or None,
                      build_year=build_year, legal_status=legal_status, balcony=balcony,
                      house_number=str(house_number).strip() or None if house_number else None,
                      building_era=building_era if building_era in photos.ERAS[:-1] else None,
                      building_class=building_class if building_class in ("economy", "comfort", "business", "premium") else None,
                      house_class=house_class if house_class in ("high", "low") else None,
                      exclude_ids=set(exclude_listing_ids or []))
    # The apartment's own listings, read so their reposts by other agents are recognised (not priced from)
    def own(listing_id):
        try:
            return client().listing(listing_id)
        except Exception:
            return None  # deleted listing: its ID is still excluded
    with ThreadPoolExecutor(4) as pool:
        subject.own_listings += [x for x in pool.map(own, subject.exclude_ids) if x]
    try:
        # Each listing comes labelled with its condition by the search itself (one search per condition)
        status = {"old": 1, "new": 2}.get(subject.building) if SEARCH_BY_BUILDING else None
        listings, ads_source = search_ads(urban_id, area * (1 - E.AREA_RANGE), area * (1 + E.AREA_RANGE), status)
        low = E.area_window(area)[0]
        if low < area * (1 - E.AREA_RANGE):  # a big flat: the smaller ads too, in their own search (the page cap)
            seen = {x["id"] for x in listings}
            listings += [x for x in search_ads(urban_id, low, area * (1 - E.AREA_RANGE), status)[0]
                         if x["id"] not in seen]
        label_first_floors(listings)
        if E.ERA_SAME_MIN and subject.building == "new" and subject.building_era in OLD_ERAS:  # comparables' eras
            photos.label_comparable_eras([x for x in listings if not why_not_comparable(x, subject)],
                                         comparable_model(), era_cache())
        if CHECK_COMPARABLE_PHOTOS:  # only listings that can be comparables: the rest never need a level
            photos.label_comparables([x for x in listings if not why_not_comparable(x, subject)],
                                     comparable_model(), level_cache())
    except Exception as e:
        return f"Could not read myhome.ge: {e}", {}
    result = estimate(listings, subject)
    result["ads_source"] = ads_source
    between = None
    if STALIN_BETWEEN and house_type == "stalin" and subject.building == "old" and result.get("ok"):
        try:  # measured on the old-building quote as it stands here, applied after the nudge
            between = stalin_between(subject, result)
        except Exception as e:
            between = {"factor": 1.0, "why": f"{type(e).__name__}: {e}"}
    # Measured before the appraiser's blend, applied after it
    poor_factor = (poor_build_factor(listings, subject, result)
                   if POOR_BUILD_CUT and poor_build and building == "new" and not made_new and result["ok"] else None)
    if made_new:
        result["building_from_complex"] = complex_name
    if home:
        result["street_home"] = {"street": home[2], "urban_id": urban_id, "street_id": street_id,
                                 "listed_urban_id": listed_urban, "ads": home[3], "all_ads": home[4]}
    if moved:
        result["street_from_description"] = {"street": description_street, "urban_id": urban_id,
                                             "street_id": street_id, "listed_urban_id": listed_urban}
    if not result["ok"]:
        return result["reason"], result
    if NEARBY:  # ads around the flat move the level a quarter of the way (nearby.py); before the appraiser's blend
        try:
            near = nearby.nudge(subject, result, estimate, label_first_floors)
        except Exception as e:
            near = {"factor": 1.0, "why": f"{type(e).__name__}: {e}"}
        result["nearby"] = near
        if near["factor"] != 1.0:
            rescale(result, near["factor"])
    if between:  # the user's rule: a Stalin-era flat halfway between old and new buildings
        result["stalin_between"] = between
        if between["factor"] != 1.0:
            rescale(result, between["factor"])
    if APPRAISER and appraiser_brief:
        if appraiser.STREET_CLASS and subject.urban_id and subject.street_id:
            try:  # the flat's same-class streets nearby, judged once per street (street_peers) and cached
                name = description_street if moved else street
                name = re.sub(r"[\s,]*(N|№|#)?\s*\d+[\w/\-]*\s*$", "", name or "").strip(" ,") or None
                street_peers.judge(subject.urban_id, subject.street_id, appraiser_model(), name)
            except Exception as e:
                result["street_peers_error"] = f"{type(e).__name__}: {e}"
        try:
            found = appraiser.appraise(subject, listings, result, appraiser_brief, appraiser_model(), appraiser_photos)
            if found:
                apply_appraiser(result, found)
        except Exception as e:
            result["appraiser_error"] = f"{type(e).__name__}: {e}"
    if poor_factor:
        rescale(result, poor_factor)
        result["poor_build"] = round(poor_factor, 4)
    class_factor = E.house_class_factor(subject)  # applied after the appraiser's blend, as measured
    if class_factor != 1.0:
        rescale(result, class_factor)
    result["house_class"] = {"class": subject.house_class, "renovated": E.house_class_renovated(subject),
                             "centre": subject.urban_id in E.HOUSE_CLASS_CENTRE, "factor": class_factor}
    save_owner_facts(urban_id, street_id, street, total_floors, build_year, legal_status, balcony, house_number)
    r = result
    names = {v: k for k, v in myhome.URBAN_IDS.items()}
    summary = (
        (f"The description puts the flat on {description_street} ({names.get(urban_id, urban_id).title()}), "
         f"not the listed address: priced there.\n" if moved else "") +
        (f"Its street is filed under {names.get(urban_id, urban_id).title()} in {home[3]} of {home[4]} myhome ads, "
         f"not under the listed {names.get(listed_urban, listed_urban).title()}: priced there.\n" if home else "") +
        (f"{complex_name} is a new residential complex: priced as a new building, not old as listed.\n"
         if made_new else "") +
        (f"The building's photos show a poor-quality new build: priced halfway to old (Soviet) buildings "
         f"(x{r['poor_build']}).\n" if r.get("poor_build") else "") +
        (f"A low-class pre-1921 house (simple yard house: ordinary ceilings and windows), flat "
         f"{'renovated' if r['house_class']['renovated'] else 'not renovated'}, "
         f"{'old centre' if r['house_class']['centre'] else 'outside the old centre'}: "
         f"x{r['house_class']['factor']} against the old ads around it, mostly better houses.\n"
         if r["house_class"]["factor"] != 1.0 else "") +
        (f"Priced as an attic floor (x{ATTIC_FACTOR} against a middle floor).\n" if attic else "") +
        (f"Renovation priced by its category from the photos (looks: {', '.join(map(str, renovation_looks))} of 6).\n"
         if E.USE_CATEGORIES and renovation_looks else "") +
        (f"A small flat: priced per m2 like one of {E.SMALL_FLAT_M2} m2.\n" if area < E.SMALL_FLAT_M2 else "") +
        (f"Priced as a duplex in a Soviet block (x{E.DUPLEX_FACTOR}).\n" if E.duplex_factor(subject) != 1.0 else "") +
        ("Priced as a luxury top floor (its own floor or lift): premium class, no top-floor cut.\n"
         if E.is_luxury_top(subject) else "") +
        (f"Its {outdoor_m2:g} m2 of terrace and balconies count for less (x{E.terrace_factor(subject):.2f}).\n"
         if E.terrace_factor(subject) != 1.0 else "") +
        (f"Its {basement_m2:g} m2 of basement count for less (x{E.basement_factor(subject):.2f}).\n"
         if E.basement_factor(subject) != 1.0 else "") +
        (f"Priced as a flat enlarged by an extension (x{E.EXTENSION_FACTOR}).\n" if E.extension_factor(subject) != 1.0 else "") +
        (f"Priced as a half-basement (x{HALF_BASEMENT_FACTOR} against other first floors).\n" if half_basement else "") +
        (f"Priced as a {(first_floor or '').replace('_', ' ')} first floor (x{E.subject_floor_factor(subject)} against a "
         f"middle floor).\n".replace("a  first", "a first")
         if floor == 1 and not half_basement and (kind_factor(first_floor, building)
                                                  or E.subject_floor_factor(subject) == E.SOVIET_FIRST_FLOOR) else "") +
        f"Read {r['listings_read']} live listings; {r['comparables_used']} comparables used "
        f"; {len(r['excluded'])} excluded (duplicates, other types, typos).\n" +
        (f"AI appraiser: the {len(r['appraiser']['picks'])} listings most like the flat "
         f"({', '.join(str(p['id']) for p in r['appraiser']['picks'])}) put it at ${r['appraiser']['usd_m2']:,.0f}/m2 "
         f"against ${r['appraiser']['level_before']:,}/m2 from all comparables: blended, x{r['appraiser']['factor']}. "
         f"{r['appraiser']['reasoning']}\n" if r.get("appraiser") else "") +
        (f"Building {r['building']['era'] or 'era unclear'}, {r['building']['class'] or 'class unclear'} (from the photos): "
         f"x{r['building']['factor']} against the neighbourhood's mix"
         + (f"; {r['building']['same_era_comparables']} comparables of the same era" if r['building']['era'] in OLD_ERAS else "")
         + ".\n" if r.get("building") and (r["building"]["era"] or r["building"]["class"]) else "") +
        (f"Priced without a balcony (x{r['no_balcony_factor']}: new building, above the first floor).\n"
         if r.get("no_balcony_factor", 1.0) != 1.0 else "") +
        (f"Owner's facts saved: "
         + ", ".join(x for x in (f"built {build_year}" if build_year else "", legal_status or "",
                                 {True: "balcony", False: "no balcony"}.get(balcony, "")) if x) + ".\n"
         if build_year or legal_status or balcony is not None else "") +
        f"Confidence: {r['confidence']}" +
        ("".join(f"\n- {p['why']}; would help: {p['would_help']}" for p in r["confidence_problems"]) + "\n") +
        f"Asking level after adjustments: ${r['asking_level_usd_m2']}/m2"
        + (f" (neighbourhood ${r['neighbourhood_level_usd_m2']}/m2, complex {r['complex']['name']} x{r['complex']['factor']}: "
           f"its {r['complex']['listings']} listings ask {r['complex']['raw'] - 1:+.0%} vs the neighbourhood).\n"
           if (r.get("complex") or {}).get("applied") else
           f" (neighbourhood ${r['neighbourhood_level_usd_m2']}/m2, street x{r['street_level']['factor']} from "
           f"{r['street_level']['listings']} listings on it).\n" if r.get("street_level") else ".\n") +
        f"Bank-appraisal level: ${r['bank_appraisal']:,.0f} "
        f"(±{BANK_BAND:.1%}: ${r['bank_appraisal_range'][0]:,.0f}-${r['bank_appraisal_range'][1]:,.0f})\n"
        f"Likely sale price: ${r['likely_sale'][0]:,.0f}-${r['likely_sale'][1]:,.0f}\n"
        f"Liquidation (sell within ~a week): ${r['liquidation'][0]:,.0f}-${r['liquidation'][1]:,.0f}\n"
        "Closest comparables (asking $/m2 -> adjusted $/m2):\n" +
        "\n".join(f"- {c['area']} m2, {c['bedrooms'] or 'rooms unknown'}, floor {c['floor']}, {c['condition']}: "
                  f"${c['ask_usd']:,} "
                  f"(${c['ask_usd_m2']} -> ${c['adjusted_usd_m2']}) {c['url']}"
                  + (f"\n  photos: {c['photo_description']}" if c.get("photo_description") else "")
                  for c in sorted((c for c in r["comparables"] if not c["outlier"]),
                                  key=lambda c: abs(c["adjusted_usd_m2"] - r["asking_level_usd_m2"]))[:6])
    )
    return summary, result

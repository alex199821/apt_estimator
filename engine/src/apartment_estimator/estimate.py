"""The price calculation. Plain code, no AI: the same apartment always gets the same numbers, and every
number traces back to the comparables table.

Steps (the "Tbilisi Apartment Estimator - Data & Algorithm Notes" doc explains each choice):
1. Keep listings like the subject: same building type, area within +-30%, real prices, real apartments.
2. Merge duplicates: one flat is often posted many times, by several agents, under different street IDs.
3. Bring each comparable to the subject: renovation as $/m2 (not %); floor, size and studio as factors.
4. Drop comparables more than 35% from the median on either side, take the median of the rest; then move it
   toward the subject's street, which can ask well above or below its neighbourhood (streets.py), or, for a
   flat in a complex that asks 15%+ above its neighbourhood, toward that complex (complexes.py).
5. Three prices: bank-appraisal level (median x m2 x APPRAISAL_FACTOR, APPRAISAL_FACTOR_OLD for an old building;
   BANK_FIRST_FLOOR is now 1.0),
   likely sale price (a share of the bank level), liquidation (sell within ~a week: a share of the likely sale
   price).
"""
from dataclasses import dataclass, field
from difflib import SequenceMatcher
import math
import re
import statistics as st

from apartment_estimator.complexes import complex_level
from apartment_estimator.streets import street_level

# myhome condition_id (from the listing's own page): 1 newly renovated, 2 old renovated,
# 3 renovation in progress, 4 repairing (needs repair), 7 green frame. 5 and 6 not seen yet: assumed
# white and black frame.
CONDITION_ID = {1: "new", 2: "old", 3: "old", 4: "white", 5: "white", 6: "black", 7: "white"}

# What renovation adds, in $/m2, compared with a newly renovated flat. Added, not multiplied: on 8 Dec 2026
# a 10% factor turned a white-frame flat in a Vake tower from $4,127 into $5,159/m2, because a percentage
# grows with the building's price and the cost of renovating does not.
# These are starting guesses: tune them on listings that state a bank valuation.
RENOVATION_USD_M2 = {"new": 0, "old": -200, "white": -400, "black": -600}
# Checked on 9 Dec 2026 against live listings in new buildings (asking $/m2 vs newly renovated, same search):
# old -208, white -370, black -540. On 10 Dec 2026 (5,968 listings, same neighbourhood and size band): new
# buildings old renovated -116, current renovation -233, repairing -269, green frame -376, white frame -449, black
# frame -524; old buildings old renovated -240, repairing -557.
# What the work costs (data/renovation_costs.json, 2026): cosmetic $58-135/m2, white frame to finished $116-270,
# black frame to finished $154-348, premium $348-579. Prices fall by about 1.5-2.5x the cost: buyers price in the
# time, the risk and the work, so these values follow market gaps, not costs.
# The subject's level from its photos (photos.LEVELS), finer than the site's labels that comparables carry.
# Comparables labelled "new" are mostly standard-to-modern flats, "old" mostly old-but-livable ones.
# Starting guesses, 9 Dec 2026: fit them on the blind test.
RENOVATION_USD_M2.update({
    "ruined": -550, "needs_full_renovation": -350, "old_livable": -200, "standard": -100, "modern": 0,
    "premium": 150, "in_progress": -300, "white_frame": -400, "black_frame": -600,
})

# The finished levels in order. A flat at the weak or strong end of its level (photos.subject_place) is priced half a
# step towards the next one (PLACE_STEP). Offline on the 112 worked-on flats, 13 Dec 2026, two separate sets of four
# looks: mean miss 6.27 -> 6.13 both times (5 flats moved, all closer; 7 moved, 6 closer).
FINISHED_LEVELS = ["needs_full_renovation", "old_livable", "standard", "modern", "premium"]
SITE_LEVELS = {"new": "modern", "old": "old_livable"}  # the site's labels on the same scale
PLACE_STEP = 0.5


# The user's categories (photos.CATEGORIES, 15 Dec 2026), $/m2 on the scale above, for the flat being priced only.
# Against standard (4): wow +200, good +100, economy or bad taste -50, old but livable -100, unlivable -250, structural
# damage -450. The user's steps; +100 / +200 fitted slightly better than +75 / +150 (143 flats, saved results: 7.61
# against 7.67) and is nearer to what sellers ask (good +150, wow another +200). False: the levels and their ends above.
USE_CATEGORIES = True
CATEGORY_USD_M2 = {6: 100, 5: 0, 4: -100, 3: -150, 2: -200, 1: -350, 0: -550}
CATEGORY_LEVEL = {6: "premium", 5: "modern", 4: "standard", 3: "old_livable", 2: "old_livable",
                  1: "needs_full_renovation", 0: "ruined"}  # the nearest level, when a person picks the category


def grade_level(looks):
    """The renovation level that the photo grades give (the user, 16 Dec 2026: the grades decide; the separate AI
    level check called 56 flats graded standard "modern"): the level of their rounded mean, or None without grades."""
    looks = [c for c in looks or [] if c in CATEGORY_LEVEL]
    return CATEGORY_LEVEL[int(st.mean(looks) + 0.5)] if looks else None


def subject_renovation(subject):
    """The subject's renovation in $/m2: the mean of its category looks; without them its level, and half a step down
    or up at the weak or strong end of it. Unfinished flats (frames, works in progress) always go by their level."""
    looks = [CATEGORY_USD_M2[c] for c in subject.renovation_looks or [] if c in CATEGORY_USD_M2]
    if USE_CATEGORIES and looks and SITE_LEVELS.get(subject.condition, subject.condition) in (*FINISHED_LEVELS, "ruined"):
        return st.mean(looks)
    own = RENOVATION_USD_M2[subject.condition]
    level = SITE_LEVELS.get(subject.condition, subject.condition)
    if not subject.renovation_place or level not in FINISHED_LEVELS:
        return own
    i = FINISHED_LEVELS.index(level) + (1 if subject.renovation_place == "strong end" else -1)
    if not 0 <= i < len(FINISHED_LEVELS):
        return own  # already the last level that way
    return own + PLACE_STEP * (RENOVATION_USD_M2[FINISHED_LEVELS[i]] - own)


# Words in a listing's text, when its page gives no condition (Georgian and English).
CONDITION_WORDS = [
    ("black", ["შავი კარკას", "black frame"]),
    ("white", ["თეთრი კარკას", "white frame", "მწვანე კარკას", "green frame"]),
    ("new", ["ახალი რემონტ", "ახალგარემონტ", "ახალი გარემონტებ", "newly renovated", "new renovation", "ევრორემონტ"]),
    ("old", ["ძველი რემონტ", "old renovat", "საჭიროებს რემონტ", "needs renovation", "სარემონტო", "სარემინტო"]),
]
NOT_COMPARABLE_WORDS = [
    ("another city", ["ბათუმ", "batumi", "ქობულეთ", "kobuleti"]),
    ("a house, not an apartment", ["კერძო სახლ", "private house", "2-story house", "two-story house",
                                   "ორსართულიანი სახლ", "four-room house"]),
    ("semi-basement", ["ნახევარსარდაფ", "semi-basement"]),
]

# Comparables within +-35% of the subject's m2 (the live search asks for the same range). Replay on the 113 test flats,
# 11 Dec 2026, night (scratch area_window2.py), within 5% / median miss: +-10% 45 / 7.0%, 15% 49 / 6.7%, 20% 49 /
# 6.0%, 25% 51 / 6.2%, 30% 54 / 5.8%, 35% 53 / 5.2%, 40% 50 / 5.9%. Was +-30%; 35% chosen for its median miss.
# Live full runs, same 112 flats (11 Dec night): +-35% (2313) within 3% 33, 5% 54, 10% 81, median 5.4%; +-30% (2331)
# 37 / 51 / 80 / 5.7%; +-30% also found no comparables for apt_033. Kept at +-35%.
AREA_RANGE = 0.35
# Big flats also take smaller ads, moved to their size by SIZE_EXPONENT (the user, 16 Dec 2026: a 290 m2 flat must see
# 120 m2 flats). From BIG_FLAT_M2 the window reaches down to BIG_FLAT_FLOOR_M2; it changes flats over 185 m2 only.
BIG_FLAT_M2 = 150
BIG_FLAT_FLOOR_M2 = 120


def area_window(area):
    """The m2 range of the comparables: +-AREA_RANGE, and for big flats down to BIG_FLAT_FLOOR_M2."""
    low = area * (1 - AREA_RANGE)
    if BIG_FLAT_M2 and area >= BIG_FLAT_M2:
        low = min(low, BIG_FLAT_FLOOR_M2)
    return low, area * (1 + AREA_RANGE)
# Bigger flats ask less per m2. Measured on 10 Dec 2026 on 5,968 live listings in 21 neighbourhoods
# (scripts/measure_market.py), against flats in the same neighbourhood, building type and condition with the
# same bedrooms: each doubling of m2 lowers $/m2 by 15.0% in old buildings and 8.9% in new ones (by band, against
# 50-65 m2: <50 +4%, 65-90 -6%, 90-120 -11%, 120+ -15%; close to a straight line in log m2). Each comparable's
# $/m2 is moved to the subject's size along this curve: (subject m2 / comparable m2) ** SIZE_EXPONENT.
SIZE_EXPONENT = {"old": math.log2(1 - 0.150), "new": math.log2(1 - 0.089)}

# The rise stops for small flats (the user, 15 Dec 2026): a flat under this many m2 gets the $/m2 of one of this size. 11
# worked-on flats under 45 m2, saved results: 8 were too high, mean miss 11.2 -> 9.0%, lean +7.4 -> +1.8; from 45 to 55 m2
# there was no lean. Any stop from 40 to 60 gives about the same. 0 = no stop.
SMALL_FLAT_M2 = 45
# Bedrooms at the same m2 barely matter, so comparables are not filtered by bedrooms (it would only cost
# comparables): against a 1-bedroom of the same m2, 2 bedrooms -0.4%, 3 bedrooms +1.7%, 4+ -1.3%, with signs
# that differ between old and new buildings. Studios ask about 3% less per m2 (old -3.3%, new -3.8%).
# Studio 0.97 removed (the user, 16 Dec 2026: it made the learning flats less accurate (data/version_test/audit): 11 flats, no gain).
BEDROOM_FACTOR = {}
MIN_USD_M2 = 300         # below this a price is a typo (one Vake listing said $2,200 for 99 m2)
DEDUPE_PRICE_GAP = 0.03  # same flat: same m2, floor, building height, street, price within 3%
OUTLIER = 0.35           # keep comparables within +-35% of the median
# Comparables in the subject's own condition only (the user, 11 Dec 2026: "focus on the same condition"), when at
# least this many. Tested that day by pricing market listings from their neighbours (scratch samecond_market.py,
# about 120 per condition): black frames in new buildings 10.7% median miss with every condition adjusted for
# renovation, 6.8% with black frames only; white frames 9.4 -> 9.0%, renovated 11.0 -> 10.7%, old renovation no
# change. On the bank test, same condition only made renovated, old and white-frame flats worse (within 10%: white
# 55 -> 50%, old 77 -> 70%) and helped the two black frames (apt_004 -14 -> -5%). So black frames only.
SAME_CONDITION_ONLY = {"black": 8}
CONDITION_CLASS = {"modern": "new", "premium": "new", "standard": "old", "old_livable": "old",
                   "needs_full_renovation": "old", "ruined": "old", "white_frame": "white", "in_progress": "white",
                   "black_frame": "black"}


def condition_class(condition):
    """A subject's condition level (RENOVATION_USD_M2) as a listing's condition class: new, old, white or black."""
    return CONDITION_CLASS.get(condition, condition)
# Bank value / our asking-level estimate. Our level is built from asking prices; appraisers take a
# bargaining discount off theirs. From the first 3 apartments checked against bank values (8 Dec 2026:
# Saburtalo $105k, Chughureti $100k, Vake $285k) about 0.94. Re-fit on 20-30 bank-valued listings.
APPRAISAL_FACTOR = 0.94
# Old buildings: their ads ask further above the bank's figure (raw asking median +6.7% on the learning list, +6.4% on
# the tuned list, 15 Dec 2026). The user's idea, built on their yes (15 Dec 2026): 0.92 for old flats, new stay 0.94.
# Saved runs re-scored: learning 9.14 -> 8.93 (and 9.05 -> 8.82), tuned 6.97 -> 7.04, locked (totals, confirmation
# only) 11.69 -> 11.54. Old flats' lean at 0.92: +1.4 learning, -0.4 tuned. 0.90 was better on learning but worse on
# the tuned list and leaves old flats too low there.
APPRAISAL_FACTOR_OLD = 0.92


def appraisal_factor(subject):
    """Bank value / our asking level for this flat: APPRAISAL_FACTOR_OLD in an old building, else APPRAISAL_FACTOR."""
    return APPRAISAL_FACTOR_OLD if subject.building == "old" else APPRAISAL_FACTOR
# Likely sale price / bank appraisal. Sellers asked 91-100% of their bank valuation (Saburtalo $95k/$105k,
# Vake $265k/$285k, Chughureti "at the bank's valuation"), and deals close at or under the asking price.
SALE_RANGE = (0.88, 0.98)
# The bank-appraisal answer is one number with a tight band of +-1.5% around it (asked for on 9 Dec 2026:
# "an exact number, or a range within 1-2%"). The band is how precisely the number is stated, not how sure we
# are: on the blind test that day the typical miss against real bank figures was 9%.
BANK_BAND = 0.015
LIQUIDATION_FACTOR = 0.75       # sell within ~a week / likely sale price (forced sales: ~70% of market)


@dataclass
class Subject:
    area: float
    floor: int
    total_floors: int
    building: str                  # "old" or "new" (myhome status_id 1 or 2)
    condition: str                 # "new", "old", "white" or "black". A renovation done when the building
                                   # opened years ago counts as "old", whatever the listing says.
    no_elevator: bool = False
    rooms: int | None = None       # myhome's count, living room included
    bedrooms: int | None = None
    street_id: int | None = None   # its street: for the street's price level, and to catch reposts of the subject
    urban_id: int | None = None    # its neighbourhood, for the street's price level
    complex_name: str | None = None  # the residential complex it is in, if named (e.g. "Lisi Veranda")
    attic: bool = False            # the flat itself is an attic (mansard) floor, not a flat with attic space added
    half_basement: bool = False    # the flat is partly below street level (half-basement, lower first floor)
    duplex: bool = False           # the flat has two or more levels joined inside
    exclusive_floor: bool = False  # it takes up its whole floor, or has its own lift (a true penthouse)
    outdoor_m2: float | None = None  # its own terrace, veranda and balconies, when they are counted in the area
    basement_m2: float | None = None  # its own basement, cellar or storeroom, when it is counted in the area
    extension: bool = False        # part of its area was added later (an extension built onto a Soviet block)
    first_floor: str | None = None  # on a first floor, its kind (FIRST_FLOOR_KINDS): from the description and photos
    photo_confidence: str | None = None  # the photo check of the renovation: high, medium, low; "none" = not shown
    renovation_place: str | None = None  # "weak end" or "strong end" of its renovation level (photos.subject_place)
    renovation_looks: list | None = None  # its renovation category in each look at the photos (photos.subject_category)
    # Facts only the owner can give (the user, 11 Dec 2026: "some info we lack can be asked from the user").
    # Saved with every quote. Only "no balcony" is priced (NO_BALCONY_FACTOR). Age: on the 13 test flats whose build
    # year could be found it did not explain the misses, and the comparables nearby already carry it. Commercial
    # status: stated in 3 of ~30,000 crawl listings after reposts (nothing to measure); it lowers the confidence.
    build_year: int | None = None    # the year the building was finished
    legal_status: str | None = None  # "residential" or "commercial" (registered as non-residential space)
    balcony: bool | None = None
    # The building's house number, from the owner or the agent's research. Without it the building is not identified:
    # on the research run (11 Dec 2026, 114 flats) such quotes were within 5% of the bank 26% of the time, against
    # 42% with it, so it lowers the confidence (high-confidence quotes within 5%: 51% -> 54%, within 10%: 78% -> 83%).
    house_number: str | None = None
    # The building's era and class from the photos (photos.subject_era): a "new" building can be from 2000-2012
    building_era: str | None = None   # photos.ERAS
    building_class: str | None = None  # economy, comfort, business, premium, unclear
    house_class: str | None = None  # a pre-1921 house's class when built, "high" or "low" (photos.subject_house_class)
    exclude_ids: set = field(default_factory=set)  # the subject's own listing IDs
    # The subject's own listings as read from the site (street, address, description, price). Used only to
    # recognise the same apartment reposted by another agent, never in the price itself.
    own_listings: list = field(default_factory=list)


SIZE_BANDS = [(0, 50, "<50 m²"), (50, 65, "50-65 m²"), (65, 90, "65-90 m²"), (90, 120, "90-120 m²"),
              (120, float("inf"), "120+ m²")]
BEDROOM_CATEGORIES = ["studio", "1 bedroom", "2 bedrooms", "3 bedrooms", "4+ bedrooms"]


def size_band(area):
    return next((name for low, high, name in SIZE_BANDS if low <= (area or 0) < high), None)


def bedroom_category(rooms, bedrooms):
    """myhome's room count includes the living room, so 1 room is a studio (whose sellers tick "1 bedroom"
    too). Otherwise the seller's bedroom count, and if that is missing, rooms - 1. Search results give both
    as text ("2", "10+")."""
    rooms, bedrooms = _count(rooms), _count(bedrooms)
    if rooms == 1:
        return "studio"
    beds = bedrooms or (rooms - 1 if rooms else None)
    return BEDROOM_CATEGORIES[min(beds, 4)] if beds else None


def _count(value):
    found = re.match(r"\s*(\d+)", str(value)) if value is not None else None
    return int(found.group(1)) if found else None


def building_of(listing):
    return {1: "old", 2: "new", 3: "under construction"}.get(listing.get("status_id"), "unknown")


def text_of(listing):
    return " ".join(str(listing.get(k) or "") for k in ("comment", "dynamic_title", "address")).lower()


def condition_of(listing):
    if listing.get("photo_level") in RENOVATION_USD_M2:  # from its photos (photos.label_comparables)
        return listing["photo_level"]
    if listing.get("condition_id") in CONDITION_ID:
        return CONDITION_ID[listing["condition_id"]]
    text = text_of(listing)
    for condition, words in CONDITION_WORDS:
        if any(w in text for w in words):
            return condition
    return "old"  # unknown: assume an ordinary lived-in flat


def usd(listing):
    price = (listing.get("price") or {}).get("2") or {}
    return price.get("price_total"), price.get("price_square")


# Asking prices by floor, measured on 10 Dec 2026 on live listings (scripts/measure_market.py sample, reposts
# merged, against middle floors of the same neighbourhood, building type, condition and size): first floor
# -5.8% in old buildings and -7.3% in new ones, top floor -3.5% in both.
MARKET_FIRST_FLOOR = 0.93
# An extra cut on a first floor's bank figure. 10 Dec 2026: x0.92, fitted on 7 first-floor flats when a first floor
# only got the flat market cut (MARKET_FIRST_FLOOR). 11 Dec the market cut became the measured cut by kind
# (FIRST_FLOOR_KINDS: dark, bright, Italian yard...), and the x0.92 stayed on top of it: a first floor was cut twice.
# Run 1827: the 16 first-floor flats came out -7.0% (median), 3 within 5%; without the extra cut +1.1%, 8 within 5%
# ("bright" first floors -18%, -12%, -9%). Off (1.0) since 11 Dec 2026, night.
BANK_FIRST_FLOOR = 1.0
# A flat that is itself the attic (mansard, sloped ceilings), against a middle floor: in place of the top floor's cut
# and the no-lift one, not on top of them (the user, 13 Dec 2026: "attic is a totally different game"). Measured on
# the full crawl, each text classified by Gemini: finished attics ask -15.4% (51 listings, 95% -22 to -11; old -16%,
# new -15%) where other top floors ask -4%. Before, x0.92 on top of the top floor's x0.97. An ordinary flat that comes
# with extra attic space is not one.
ATTIC_FACTOR = 0.85
# A flat partly below street level (half-basement, semi-basement, "lower first floor") asks less than other first
# floors: -19% in old buildings (61 listings, 95% range -23% to -11%), -23% in new ones (9 listings, wide), measured
# on 11 Dec 2026 on the full crawl from the listing texts. A "high" first floor asks about the same as any other
# (+0% old, +2% new): no factor for it.
HALF_BASEMENT_FACTOR = 0.82
# A flat in a new building, above the first floor, that has no balcony (the owner or the research says so). Measured
# on 11 Dec 2026 on the full crawl (scripts/measure_owner_facts.py): new-building listings whose text says "no balcony"
# ask -5% to -7% against those that mention one, in the same neighbourhood, condition and size band (floor 2+, 16
# listings, 95% -16% to +4%; all floors -9% after the street's level, 23). The bank leans the same way: of the test
# flats, both such flats are priced too high (apt_042 +18.8%, apt_110 +15.0%). Old buildings: no factor (+7%, 20
# listings, wide: there a missing balcony is often one glazed into the rooms, so its m2 are already in the area).
# First floors and half-basements rarely have one and are priced by their own kind.
NO_BALCONY_FACTOR = 0.95
# What kind of first floor it is (the user, 11 Dec 2026: in a Soviet block a minus, onto a dark Italian yard a big
# minus, with its own garden or terrace neutral or a plus). Each replaces MARKET_FIRST_FLOOR for the subject, by
# building type. Measured on 11 Dec 2026 against the middle floors of the same neighbourhood, building type,
# condition and size band (scripts/measure_first_floor.py): an Italian yard from every first floor's text (old:
# -13%, 97 listings, 95% -14 to -10) and photos (-13%, 56); daylight from the photos of 492 first floors (old: dark
# -9% of 172, normal -2% of 93, bright 0% of 17; new: dark -23% of 54 (95% -29 to -15), normal -8% of 72, bright
# -2% of 47); own garden or terrace about neutral (photos: +1% of 21 new; windows onto own garden or greenery 0%
# of 46 old, -1% of 31 new; the text's -15% in new buildings counts the yard in the area). Old bright first floors
# (17, too few) are taken as normal.
FIRST_FLOOR_KINDS = {
    # Italian yard 0.87 removed: priced as an ordinary first floor (the user, 16 Dec 2026: it made the learning flats less accurate (data/version_test/audit): 4 flats 18.6 -> 13.2%).
    "italian_yard": {"old": 0.93, "new": 0.93},
    # An Italian yard with 2+ low-quality signs (low_quality_signs): -18.8% (31 listings, 95% -26 to -12), where yards
    # with 0-1 signs ask -2.2% (25). Built 13 Dec 2026 (the user, from apt_008); the others keep the yards' average.
    "run_down_yard": {"old": 0.81, "new": 0.81},
    "dark": {"old": 0.91, "new": 0.77},
    # Normal light (old 0.98, new 0.92) removed: priced as an ordinary first floor (the user, 16 Dec 2026: it made the learning flats less accurate (data/version_test/audit)).
    "normal": {"old": 0.93, "new": 0.93},
    "bright": {"old": 0.98, "new": 0.98},
    "own_garden": {"old": 0.98, "new": 0.98},
    # Low quality from the photos (low_quality_signs): old buildings with 2+ signs -11% against middle floors (93
    # listings: 2 signs -11.3%, 3+ -11.7%; 0-1 signs about 0%); new buildings with small windows -25% (24 listings,
    # 95% -36 to -19). Measured 11 Dec 2026 on the 508 judged first floors (scratch quality.py).
    "low_quality": {"old": 0.89, "new": 0.76},
}
# A first floor in a Soviet block (old building of 5+ floors; the user, 13 Dec 2026: it gets its own cut, and an
# Italian-yard house is not one) is cut at least this much, whatever its photos show. The market asks -5.5% there
# (399 first floors, 95% -7.4 to -3.2; Saburtalo -9%, Vake -10%, about 0 in Gldani and Varketili); the bank cuts more.
# On the last 4 full runs: the same flats within 5%, a slightly lower mean miss in each (apt_095 +27 -> +17%).
SOVIET_MIN_FLOORS = 5
SOVIET_FIRST_FLOOR = 0.90


def floor_factor(floor, total_floors, no_elevator=False):
    """Asking-price factor of a floor (the market's, for comparables and the subject alike)."""
    if floor == 1:
        return MARKET_FIRST_FLOOR
    if total_floors and floor == total_floors:
        return 0.97 * (0.95 if no_elevator else 1.0)  # top floor; without a lift, worse
    return 1.0


def kind_factor(kind, building):
    """A first-floor kind's factor against a middle floor (FIRST_FLOOR_KINDS), or None for no known kind."""
    return (FIRST_FLOOR_KINDS.get(kind) or {}).get(building) if kind else None


def low_quality_signs(photos):
    """How many signs of a low-quality ground floor the photos show: small windows, bars, low ceiling, cheap or worn
    finishes, a worn entrance."""
    p = photos or {}
    return sum([p.get("window_size") == "small", p.get("window_bars") == "yes", p.get("ceiling") == "low",
                p.get("finish") == "low", p.get("entrance") == "worn"])


def mostly_small_windows(photos):
    """At least half of the living rooms and bedrooms have small or high-set windows, counted room by room
    (photos.assess_windows). One answer for the whole flat missed apt_110: "large", from its living room, with both
    bedrooms lit by strips under the ceiling. New buildings (13 Dec 2026, 188 first floors): such flats ask -31% (10),
    flats partly below the street -22% (31), flats without small windows -9% (145): priced as low quality (0.76)."""
    w = (photos or {}).get("windows") or {}
    small = w.get("rooms_small_or_high") or 0
    rooms = small + (w.get("rooms_ordinary") or 0) + (w.get("rooms_large") or 0)
    return rooms > 0 and small >= rooms / 2


def first_floor_kind(text=None, photos=None, building=None):
    """A first floor's kind from what its description states (scripts/measure_first_floor.FirstFloor) and what its
    photos show (photos.FirstFloorView), the strongest first: Italian yard, low quality (old: 2+ signs; new: small
    windows), dark, own garden, then the daylight the photos show (bright or normal); None when none is clear."""
    t, p = text or {}, photos or {}
    if t.get("italian_yard") or p.get("italian_yard") == "yes":
        return "run_down_yard" if low_quality_signs(p) >= 2 else "italian_yard"
    if building == "new" and mostly_small_windows(p):
        return "low_quality"
    if (building == "old" and low_quality_signs(p) >= 2) or (building == "new" and p.get("window_size") == "small"):
        return "low_quality"
    if p.get("light") == "dark":
        return "dark"
    # Own garden only when the photos show it: a text claim alone measured -15% in new buildings (the yard often a
    # shared lawn or counted in the m2), and apt_005's "own yard" is a shared communal lawn in its photos
    if p.get("private_outdoor") == "yes":
        return "own_garden"
    if p.get("light") in ("bright", "normal"):
        return p["light"]
    return None


def listing_floor_factor(listing):
    """A comparable's floor factor: a first floor its text calls a half-basement or an Italian yard (the
    "first_floor_kind" set from data/first_floor_facts.json) is priced as one, so it does not pull the level down."""
    kind = listing.get("first_floor_kind") if listing.get("floor") == 1 else None
    if kind == "half_basement":
        return MARKET_FIRST_FLOOR * HALF_BASEMENT_FACTOR
    factor = kind_factor(kind, "old" if listing.get("status_id") == 1 else "new")
    return factor or floor_factor(listing.get("floor"), listing.get("total_floors"))


def text_first_floor_kind(facts):
    """The kind a first floor's text alone gives (scripts/measure_first_floor.FirstFloor), for comparables."""
    if not facts:
        return None
    return "half_basement" if facts.get("half_basement") else "italian_yard" if facts.get("italian_yard") else None


# A "new" building's class (the user, 11 Dec 2026: "a 2009 building should not be compared to the same standard as
# a 2024 premium building"). Measured on 590 market listings judged from their photos (scripts/measure_building_class.py)
# against the same neighbourhood, condition and size band: economy -6.9% (73 listings), business +3.3% (92; built
# 2013 or later +3.6%), premium +45% (13: capped at the complex premium, 1.15), comfort and unclear 0. By era,
# 2000-2012 -8.5% (50), but on the test flats (scripts/replay.py, run 1444 inputs) the era made the quotes worse
# (within 5%: 43 -> 39 with same-era comparables, 41 with era factors) while the class alone made them better
# (43 -> 48): so only the class is priced. OLD_ERAS / ERA_SAME_MIN (same-era comparables first) stay off: they cost
# apt_055 (+5 -> -17%) and apt_003 (-1 -> -16%).
OLD_ERAS = ("before 2000", "2000-2012")
ERA_SAME_MIN = None  # off; a number turns on same-era comparables for older buildings
# Economy 0.93 removed (the user, 16 Dec 2026: it made the learning flats less accurate (data/version_test/audit): 14 flats 10.1 -> 8.5%).
CLASS_FACTOR = {"business": 1.036, "premium": 1.15}
# Buildings finished 2013-2019 (era from the photos) came out low against their own asking prices: on 1,962 market
# listings with a photo era, each priced from its neighbourhood's comparables like a quote (11 Dec 2026, night,
# scratch era_market_check.py), renovated flats in 2013-2019 buildings came out -3.7% (193 listings) against -0.7%
# for the other eras (635): x1.031 (bootstrap 95% x1.004 to x1.054; with white frames x1.024). On the subject only:
# it corrects the method's own lean, as measured. The test flats leaned the same way (30 flats, -4.8%).
SUBJECT_ERA_FACTOR = {"2013-2019": 1.03}


def building_factor(era, building_class):
    """A new building's asking-price factor against its neighbourhood's mix, from its class (era not priced)."""
    return CLASS_FACTOR.get(building_class, 1.0)


def no_balcony_factor(subject):
    """NO_BALCONY_FACTOR for a new-building flat above the first floor stated to have no balcony, else 1."""
    return (NO_BALCONY_FACTOR if subject.balcony is False and subject.building == "new" and subject.floor >= 2
            and not subject.half_basement else 1.0)


# A duplex in a Soviet block (old building of 5+ floors; the user, 13 Dec 2026, from apt_033) asks -8.4% against flats
# of its size and floor (67 listings, 95% -17 to -1). New buildings' duplexes ask -11% (104), but the two test flats
# disagree (apt_005 +8 -> -4%, apt_112 -7 -> -17%), so they get no cut for now.
# 0.92 removed (the user, 16 Dec 2026: it made the learning flats less accurate (data/version_test/audit)).
DUPLEX_FACTOR = 1.0


def duplex_factor(subject):
    return (DUPLEX_FACTOR if subject.duplex and subject.building == "old"
            and (subject.total_floors or 0) >= SOVIET_MIN_FLOORS else 1.0)


# A big terrace inside the listed m2: up to TERRACE_FREE_SHARE of the area costs the same as any other flat's, the m2 above that
# count TERRACE_WEIGHT. Measured 13 Dec 2026 on 281 new-building listings whose text states the outdoor m2 (the user,
# from apt_092: 36 of 97 m2): share 10-30% about 0% (156), over 30% -18% (95; 95% -23 to -13). This curve fits them best.
# 16 Dec 2026 (the user): the cut starts at 30% of the area. Re-measured on 95 new-building market ads whose text
# gives the outdoor m2 inside the total (data/version_test/terrace_basement): share 10-20% -5%, 20-30% -2% (within
# luck), 30-40% -18%, over 40% -22%; old buildings no drop (19 ads). The m2 above 30% count 0.15 (best fit from 30%).
TERRACE_FREE_SHARE = 0.30
TERRACE_WEIGHT = 0.15


def terrace_factor(subject):
    if not subject.outdoor_m2 or subject.building != "new" or not 0 < subject.outdoor_m2 < subject.area:
        return 1.0
    return 1 - (1 - TERRACE_WEIGHT) * max(0.0, subject.outdoor_m2 / subject.area - TERRACE_FREE_SHARE)


# A basement, cellar or storeroom counted inside the listed m2 (the user, 16 Dec 2026): its m2 count BASEMENT_WEIGHT
# of a living m2. Market ads that state it are too few to measure (30; old -1%, new -13% on 9). Chosen on the learning
# and tuned flats whose text gives living + basement = total (data/version_test/terrace_basement): 0.75 is the weight
# that improves both lists (learning 8.49 -> 8.33, tuned 7.53 -> 7.48 on 4 flats; 0.50 learning 8.19, tuned 7.58).
BASEMENT_WEIGHT = 0.75


def basement_factor(subject):
    if not subject.basement_m2 or not 0 < subject.basement_m2 < subject.area:
        return 1.0
    return 1 - (1 - BASEMENT_WEIGHT) * subject.basement_m2 / subject.area


# A flat in a Soviet block enlarged by an extension: -8.1% (106 listings of 5+ floors, 95% -10.8 to -5.7; 13 Dec 2026,
# from apt_024, a Khrushchev flat built out to 96 m2).
# 0.92 removed (the user, 16 Dec 2026: it made the learning flats less accurate (data/version_test/audit)).
EXTENSION_FACTOR = 1.0


def extension_factor(subject):
    return (EXTENSION_FACTOR if subject.extension and subject.building == "old"
            and (subject.total_floors or 0) >= SOVIET_MIN_FLOORS else 1.0)


# A flat in a LOW-class pre-1921 house (photos.subject_house_class: a simple yard house with low or normal ceilings and
# ordinary windows, not a merchant's house) is priced from old ads that are mostly better houses: in the old centre 60-77%
# of pre-1921 ads are high class. The user, 15 Dec 2026: the cut differs for a renovated and an unrenovated flat.
# Measured on 878 market ads graded from their photos (data/version_test/pre1921/class_by_reno.py): asking $/m2 against
# old ads of the same area, renovation and size, the low class's price against its area's high/low mix. Old centre, not
# renovated (old renovation or needs repair): -7.3% (76 low ads; 95% -15 to -2); renovated -2.2% (125). Elsewhere -3.7% and
# -0.8%. On our 12 pre-1921 flats with bank values (saved prices): mean miss 8.5 -> 7.5%, 4 better, 2 worse.
# High-class houses get nothing (+1 to +4%, not clear). Only houses of up to HOUSE_CLASS_MAX_FLOORS floors.
HOUSE_CLASS_CENTRE = {61, 27, 66, 67, 64}  # Abanotubani, Chugureti, Mtatsminda, Sololaki, Vera (myhome urban_id)
HOUSE_CLASS_CUT = {("centre", False): 0.927, ("centre", True): 0.978, ("other", False): 0.963, ("other", True): 0.992}
HOUSE_CLASS_MAX_FLOORS = 5
HOUSE_CLASS_RENOVATED = 4  # mean renovation category from which a flat counts as renovated (4 = standard)


# Is it a pre-1921 house at all? The photos alone are not enough: on 15 Dec 2026 they called a Khrushchev block (new_062,
# tagged so on its ad) and a 5-storey block in central Saburtalo (new_046) pre-1921, and the user caught it. So the ad's
# words go first: its text, then its building-type tag. A Soviet project named there rules it out; an Italian or Tbilisi
# yard named there makes it one anywhere; with neither, the photos decide only in the historic centre, where such houses
# stand.
SOVIET_PROJECT = re.compile(r"ხრუშჩ|ხრუშო|khrush|krush|хрущ|სტალინ|stalin|сталин|ჩეხურ|czech|чешск|მოსკოვის(?! გამზ| ქუჩ)"
                            r"|moscow (?:project|type)|московск|ლვოვ|lviv|lvov|львов|კავლაშვილ|ყავლაშვილ|kavlashvil|თუხარელ"
                            r"|tukharel|ლენინგრად|leningrad|ქალაქური|city[- ](?:project|type)|urban[- ](?:project|type)"
                            r"|მეტრომშენ|metromshen", re.I)
YARD_HOUSE = re.compile(r"იტალიურ(?:ი)? ეზო|თბილისურ(?:ი)? (?:დიდ )?ეზო|italian[- ](?:yard|court|style)|tbilisi (?:yard|court)",
                        re.I)
SOVIET_TAGS = {"city"}  # myhome's "City" tag (a Soviet city project); the other tags match SOVIET_PROJECT
YARD_TAGS = {"italian"}
# myhome's building-type tag (project_type_id) where it names one: 17 Italian, 4 Khrushchev, 5 Czech, 6 City, 2 Kavlashvili
PROJECT_TYPE_IDS = {17: "Italian", 4: "Khrushchev", 5: "Czech", 6: "City", 2: "Kavlashvili"}


def pre_1921_from_words(tag=None, text=None):
    """"yes", "no" or None (the words say nothing): from the ad's text first, then its building-type tag."""
    if text:
        if SOVIET_PROJECT.search(text):
            return "no"
        if YARD_HOUSE.search(text):
            return "yes"
    if tag:
        if SOVIET_PROJECT.search(tag) or tag.strip().lower() in SOVIET_TAGS:
            return "no"
        if YARD_HOUSE.search(tag) or tag.strip().lower() in YARD_TAGS:
            return "yes"
    return None


def needs_house_class(urban_id, tag=None, text=None):
    """Whether the photos should be asked at all (pre_1921_class would use their answer)."""
    words = pre_1921_from_words(tag, text)
    return words == "yes" or (words is None and urban_id in HOUSE_CLASS_CENTRE)


def pre_1921_class(found, urban_id, tag=None, text=None):
    """The house class to price by ("high", "low" or None): photos.subject_house_class's answer, kept only when the
    words do not rule the house out, and, when they say nothing, only in the historic centre (HOUSE_CLASS_CENTRE)."""
    if not needs_house_class(urban_id, tag, text) or not found or found.get("build_class") not in ("high", "low"):
        return None
    return found["build_class"]


def house_class_renovated(subject):
    """Whether the flat counts as renovated for the house-class cut: its photo category, else its condition."""
    if subject.renovation_looks:
        return st.mean(subject.renovation_looks) >= HOUSE_CLASS_RENOVATED
    return subject.condition == "new"


def house_class_factor(subject):
    """The cut for a flat in a low-class pre-1921 house (HOUSE_CLASS_CUT), 1.0 for every other flat."""
    if (subject.house_class != "low" or subject.building != "old"
            or (subject.total_floors or 99) > HOUSE_CLASS_MAX_FLOORS):
        return 1.0
    where = "centre" if subject.urban_id in HOUSE_CLASS_CENTRE else "other"
    return HOUSE_CLASS_CUT[(where, house_class_renovated(subject))]


def is_luxury_top(subject):
    """A top floor with its whole floor or a lift to itself, in a new business or premium building: priced as premium
    class and without the top floor's cut. The user's rule (13 Dec 2026, from apt_104), not a market measurement:
    flats merely called penthouses ask no more per m2 (150 m2 and up -14%, 62 listings), and only 13 listings say
    they have the whole floor, too few and too mixed to measure."""
    return (subject.exclusive_floor and subject.building == "new" and subject.floor == subject.total_floors
            and subject.building_class in ("business", "premium"))


def subject_class(subject):
    return "premium" if is_luxury_top(subject) else subject.building_class


def subject_floor_factor(subject):
    """The subject's floor factor: an attic's own, or its first-floor kind when known (a half-basement keeps its own)."""
    if subject.attic:
        return ATTIC_FACTOR
    if is_luxury_top(subject):
        return 1.0
    factor = kind_factor(subject.first_floor, subject.building) if subject.floor == 1 and not subject.half_basement else None
    factor = factor or floor_factor(subject.floor, subject.total_floors, subject.no_elevator)
    if (subject.floor == 1 and not subject.half_basement and subject.building == "old"
            and (subject.total_floors or 0) >= SOVIET_MIN_FLOORS):
        return min(factor, SOVIET_FIRST_FLOOR)
    return factor


def why_not_comparable(listing, subject):
    total, per_m2 = usd(listing)
    area = listing.get("area") or 0
    if listing["id"] in subject.exclude_ids:
        return "the subject's own listing"
    repost = repost_of_subject(listing, subject)  # first: agents label one flat differently (old/new, size)
    if repost:
        return f"repost of the subject ({repost})"
    if not total or not per_m2:
        return "no price in USD"
    if per_m2 < MIN_USD_M2:
        return f"price is a typo (${per_m2}/m2)"
    if listing.get("price_from"):
        return "'price from' listing"
    low, high = area_window(subject.area)
    if not low <= area <= high:
        return "other size"
    if (listing.get("floor") or 0) <= 0:
        return "basement"
    if building_of(listing) != subject.building:
        return "other building type"
    if subject.building == "old" and listing.get("project_id"):
        return "developer project"
    text = text_of(listing)
    for reason, words in NOT_COMPARABLE_WORDS:
        if any(w in text for w in words):
            return reason
    return None


# Reposts of the subject. Agents repost one flat with another street ID, the street in the other language,
# the area rounded (89 vs 89.7 m2) and the map pin anywhere (one was 9 km off), so pins are never used.
# Same size and floor is required; then any one sign of the same flat is enough. Dropping a real look-alike
# flat costs one comparable; keeping a repost leaks the subject's own price into its estimate.
REPOST_AREA = (3, 0.05)      # m2 apart, or share of the area, whichever is larger (agents round: 57 vs 60 m2)
REPOST_TEXT_SIMILARITY = 0.5
REPOST_PRICE_GAP = 0.03  # same size and floor at nearly the same price: on 9 Dec 2026 three reposts got
                         # through with $97,500 vs $97,000, $56,000 vs $56,000 and $125,000 vs $125,000
PHONE = re.compile(r"(?:\+?995[\s-]?)?\b5\d{2}[\s-]?\d{2,3}[\s-]?\d{2,3}(?:[\s-]?\d{2,3})?\b")


def _plain(text):
    return re.sub(r"\s+", " ", re.sub(r"<[^>]+>|&\w+;", " ", text or "")).strip().lower()


def _figures(text):
    # Sums of money written in a description ($145,000 / 145 000$ / 145.000): brokers copy the bank figure.
    text = PHONE.sub(" ", _plain(text))
    found = {int(re.sub(r"\D", "", m)) for m in re.findall(r"(?<![\d.,])\d{1,3}(?:[ ,.]\d{3})+(?![.,]?\d)", text)}
    found |= {int(m) for m in re.findall(r"(?<!\d)\d{5,7}(?!\d)", text)}
    return {n for n in found if n >= 10_000}


def _street(address):
    # "Tariel Street 5", "ტარიელის ქ. 5" -> "tariel" / "ტარიელის": the street name without number or "street".
    words = re.sub(r"[\d#№.,;:()/-]+", " ", (address or "").lower()).split()
    return " ".join(w for w in words if w not in {"st", "street", "str", "ქ", "ქუჩა", "გამზ", "გამზირი", "ave",
                                                   "avenue", "კ", "მ/რ", "დას"}) or None


def repost_of_subject(listing, subject):
    area = listing.get("area") or 0
    if abs(area - subject.area) > max(REPOST_AREA[0], subject.area * REPOST_AREA[1]):
        return None
    if listing.get("floor") != subject.floor or listing.get("total_floors") != subject.total_floors:
        return None
    own = list(subject.own_listings)
    if subject.street_id:
        own.append({"street_id": subject.street_id})
    text = _plain(listing.get("comment"))
    figures = _figures(listing.get("comment"))
    price = usd(listing)[0]
    for mine in own:
        if mine.get("street_id") and listing.get("street_id") == mine["street_id"]:
            return "same street"
        if _street(mine.get("address")) and _street(mine.get("address")) == _street(listing.get("address")):
            return "same street name"
        shared = figures & _figures(mine.get("comment"))
        if shared:
            return f"same figure in the description ({min(shared):,})"
        mine_text = _plain(mine.get("comment"))
        if text and mine_text and SequenceMatcher(None, text[:800], mine_text[:800]).ratio() >= REPOST_TEXT_SIMILARITY:
            return "same description"
        mine_price = usd(mine)[0]
        if price and mine_price and abs(price / mine_price - 1) <= REPOST_PRICE_GAP:
            return "same price"
    return None


def same_flat(a, b):
    if abs((a.get("area") or 0) - (b.get("area") or 0)) >= 1:
        return False
    if a.get("floor") != b.get("floor") or a.get("total_floors") != b.get("total_floors"):
        return False
    gap = abs(usd(a)[0] / usd(b)[0] - 1)
    # Agents post one flat under different street IDs, so an identical price is enough without the street
    return (a.get("street_id") == b.get("street_id") and gap <= DEDUPE_PRICE_GAP) or gap <= 0.005


def select(listings, subject):
    """(comparables, excluded): excluded is a list of (listing id, reason)."""
    excluded, candidates = [], []
    for listing in listings:
        reason = why_not_comparable(listing, subject)
        if reason:
            excluded.append((listing["id"], reason))
        else:
            candidates.append(listing)
    kept = []
    for listing in sorted(candidates, key=lambda s: s["id"]):  # the oldest post of a flat stays
        twin = next((k for k in kept if same_flat(k, listing)), None)
        if twin:
            excluded.append((listing["id"], f"duplicate of {twin['id']}"))
        else:
            kept.append(listing)
    return kept, excluded


def adjust(listing, subject):
    """The comparable's asking $/m2, as if it were the subject (its renovation, floor, size and studio)."""
    _, per_m2 = usd(listing)
    renovated = per_m2 - RENOVATION_USD_M2[condition_of(listing)] + subject_renovation(subject)
    era = (building_factor(subject.building_era, subject_class(subject))
           * SUBJECT_ERA_FACTOR.get(subject.building_era, 1.0)
           / building_factor(listing.get("era"), listing.get("building_class"))
           if subject.building == "new" and (subject.building_era or subject.building_class) else 1.0)
    floor = (subject_floor_factor(subject)
             * (HALF_BASEMENT_FACTOR if subject.half_basement else 1.0) * duplex_factor(subject)
             * terrace_factor(subject) * basement_factor(subject) * extension_factor(subject) * no_balcony_factor(subject) / listing_floor_factor(listing))
    size = (max(subject.area, SMALL_FLAT_M2) / listing["area"]) ** SIZE_EXPONENT.get(subject.building, 0)
    subject_kind = bedroom_category(subject.rooms, subject.bedrooms)
    studio = 1.0  # only when the subject's rooms are known: an unknown subject could be either
    if subject_kind:
        studio = (BEDROOM_FACTOR.get(subject_kind, 1.0)
                  / BEDROOM_FACTOR.get(bedroom_category(listing.get("room"), listing.get("bedroom")), 1.0))
    return renovated * floor * size * studio * era


# How far to trust a quote (the user, 11 Dec 2026: every quote gets a confidence, and a low one says why, so the
# owner can give more). Each problem is a sign, known before any bank figure, that the quote may miss. Measured on
# the 114 test flats (run 2026-12-11_0637, scratch conf_signals.py), within 5% of the bank: standard error of the
# comparables (spread of the middle half / sqrt(n)) under 1.5% 59%, 2.5% and over 31% / 20%; no comparable on the
# same street 19% (any 47%); fewer than 15 comparables 17%; renovation not clear in the photos 0% (8 flats); white
# or black frame 36% (within 10%: 55 vs 73%); street not in the street table 26% (in it 47%). Together: no problem
# (32% of flats) 62% within 5% and 84% within 10%; one problem 45% / 68%; two or more 18% / 56%.
CONFIDENCE_MIN_COMPARABLES = 15
CONFIDENCE_MAX_SE = 0.025
CONFIDENCE_MIN_STREET_LISTINGS = 20
PROBLEMS = {
    "few_comparables": ("only {n} comparable flats nearby",
                        "the exact address, or flats in the same building or street that are for sale or sold"),
    "comparables_disagree": ("the comparable flats disagree (the middle half spans {spread:.0%} of the price)",
                             "the building or complex name, the exact address, the year it was built, and photos "
                             "of the building and view"),
    "no_same_street": ("no comparable flat on the same street",
                       "the exact address or the building's name, to find flats in the same building"),
    "street_unknown": ("the street is not known",
                       "the exact street address"),
    # The street is known, but too few of its listings to be sure of its own price level (its factor is shrunk
    # toward the neighbourhood's): the address cannot help, sales in the building or street can
    "street_thin": ("{street_listings} listings on this street (under 20): too few to be sure of its own price level",
                    "recent sale prices of flats in the same building or on the same street"),
    "renovation_unclear": ("the photos do not show the renovation clearly",
                           "more interior photos: every room, the kitchen and the bathroom"),
    "frame": ("a white or black frame: the price depends on the work still to do",
              "what has been done so far (plaster, floors, wiring, windows), with photos"),
    "building_unidentified": ("the building is not identified (no house number)",
                              "the house number, and the building's number of floors"),
    "commercial_status": ("registered as commercial (non-residential) space: banks may value it differently, and "
                          "this quote does not price that", "the bank's own valuation, or the public registry extract"),
}


def quote_confidence(subject, used, same_street, street):
    """(level, problems): high with no problem, medium with one, low with two or more. Each problem is
    {"code", "why", "would_help"}."""
    v = sorted(used)
    n = len(v)
    spread = (v[int(n * .75)] - v[int(n * .25)]) / st.median(v) if n >= 4 else 1.0
    found = []
    if n < CONFIDENCE_MIN_COMPARABLES:
        found.append("few_comparables")
    if spread / n ** 0.5 >= CONFIDENCE_MAX_SE:
        found.append("comparables_disagree")
    if subject.street_id and same_street == 0:
        found.append("no_same_street")
    if not subject.street_id:
        found.append("street_unknown")
    elif not street or street.get("listings", 0) + (street.get("peers") or {}).get("listings", 0) \
            < CONFIDENCE_MIN_STREET_LISTINGS:
        found.append("street_thin")
    if subject.photo_confidence in ("medium", "low", "none"):
        found.append("renovation_unclear")
    if condition_class(subject.condition) in ("white", "black"):
        found.append("frame")
    if not subject.house_number:
        found.append("building_unidentified")
    if subject.legal_status == "commercial":
        found.append("commercial_status")
    problems = [{"code": c, "why": PROBLEMS[c][0].format(n=n, spread=spread,
                                                                street_listings=(street or {}).get("listings", 0)), "would_help": PROBLEMS[c][1]}
                for c in found]
    return ("high" if not problems else "medium" if len(problems) == 1 else "low"), problems


def estimate(listings, subject):
    comparables, excluded = select(listings, subject)
    need = SAME_CONDITION_ONLY.get(condition_class(subject.condition))
    if need:  # priced from its own condition only, when there are enough
        same = [c for c in comparables if condition_class(condition_of(c)) == condition_class(subject.condition)]
        if len(same) >= need:
            excluded += [(c["id"], "other condition") for c in comparables if c not in same]
            comparables = same
    if ERA_SAME_MIN and subject.building == "new" and subject.building_era in OLD_ERAS:  # its own era first
        same = [c for c in comparables if c.get("era") in OLD_ERAS]
        if len(same) >= ERA_SAME_MIN:
            excluded += [(c["id"], "newer building") for c in comparables if c not in same]
            comparables = same
    if not comparables:
        return {"ok": False, "reason": "No comparable listings. Search a wider area.",
                "excluded": [{"id": i, "reason": r} for i, r in excluded], "listings_read": len(listings)}
    rows = []
    for c in comparables:
        total, per_m2 = usd(c)
        rows.append({"id": c["id"], "url": f"https://www.myhome.ge/en/pr/{c['id']}/",
                     "area": c.get("area"), "floor": f"{c.get('floor')}/{c.get('total_floors')}",
                     "bedrooms": bedroom_category(c.get("room"), c.get("bedroom")),
                     "condition": condition_of(c), "photo_description": c.get("photo_description"),
                     "ask_usd": total, "ask_usd_m2": per_m2,
                     "adjusted_usd_m2": round(adjust(c, subject))})
    median = st.median(r["adjusted_usd_m2"] for r in rows)
    for r in rows:
        r["outlier"] = abs(r["adjusted_usd_m2"] / median - 1) > OUTLIER
    # Every ad far from the middle (e.g. only two, at $1,000 and $2,400 per m2): none can be called the odd one out,
    # so all are used and the quote's confidence is low. Before 14 Dec 2026 this crashed.
    far_apart = all(r["outlier"] for r in rows)
    if far_apart:
        for r in rows:
            r["outlier"] = False
    used = [r["adjusted_usd_m2"] for r in rows if not r["outlier"]]
    same_street = sum(1 for c, r in zip(comparables, rows)
                      if not r["outlier"] and subject.street_id and c.get("street_id") == subject.street_id)
    street = street_level(subject.urban_id, subject.street_id, subject)
    complex_ = complex_level(subject, street)
    neighbourhood_level = st.median(used)  # asking level of the neighbourhood's comparables, $/m2
    if complex_ and complex_["applied"]:   # its complex, blended with its street, in place of the street factor
        level = neighbourhood_level * complex_["factor"]
    else:
        level = neighbourhood_level * (street["factor"] if street else 1.0)
    low, _, high = st.quantiles(used, n=4) if len(used) >= 2 else (level, level, level)
    if far_apart:  # quartiles of two ads run past both, even below zero
        low, high = min(used), max(used)
    area = subject.area

    def money(x):
        return round(x, -3)

    confidence = quote_confidence(subject, used, same_street, street)
    if far_apart:
        confidence = ("low", confidence[1])
    bank_factor = appraisal_factor(subject) * (BANK_FIRST_FLOOR if subject.floor == 1 else 1.0)
    bank = level * area * bank_factor
    sale = (bank * SALE_RANGE[0], bank * SALE_RANGE[1])
    return {
        "ok": True,
        "confidence": confidence[0],          # high, medium or low (quote_confidence)
        "ads_far_apart": far_apart,  # no ad within OUTLIER of the middle: all used
        "confidence_problems": confidence[1],  # why it is not high, and what would help
        "same_street_comparables": same_street,
        "owner_facts": {"build_year": subject.build_year, "legal_status": subject.legal_status,
                        "balcony": subject.balcony, "house_number": subject.house_number},  # saved; only no balcony priced
        "no_balcony_factor": no_balcony_factor(subject),
        "building": {"era": subject.building_era, "class": subject.building_class,
                     "factor": building_factor(subject.building_era, subject_class(subject))
                     if subject.building == "new" else 1.0,
                     "same_era_comparables": sum(1 for c in comparables if c.get("era") in OLD_ERAS)},
        "listings_read": len(listings),
        "comparables_used": len(used),
        "asking_level_usd_m2": round(level),
        "neighbourhood_level_usd_m2": round(neighbourhood_level),
        "street_level": street,  # None when the street is unknown or has no listings in the table
        "complex": complex_,     # None when no complex is named or it is not in the directory
        "bank_appraisal": money(bank),
        "bank_appraisal_range": [round(money(bank) * (1 - BANK_BAND), -2), round(money(bank) * (1 + BANK_BAND), -2)],
        # Where the middle half of the comparables would put it: the spread of the market, for diagnosis
        "comparables_spread": [money(low * area * bank_factor), money(high * area * bank_factor)],
        "likely_sale": [money(sale[0]), money(sale[1])],
        "liquidation": [money(sale[0] * LIQUIDATION_FACTOR), money(sale[1] * LIQUIDATION_FACTOR)],
        "comparables": sorted(rows, key=lambda r: -r["adjusted_usd_m2"]),
        "excluded": [{"id": i, "reason": r} for i, r in excluded],
    }

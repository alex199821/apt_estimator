# The algorithm on live listings captured on 8 Dec 2026, checked against the banks' real valuations.
# Careful: APPRAISAL_FACTOR (0.94) was fitted on these same 3 apartments, so passing here is not proof of
# accuracy on new ones. Add every new bank-valued apartment here before changing a factor.
# The band is 8% since 15 Dec 2026 (was 6%): with the user's 0.92 for old flats, "sab" comes out -7.6% (the user:
# "widen the check of course"); the factor was chosen on the learning, tuned and locked lists, not on these 3.
import pytest

from apartment_estimator.estimate import Subject, estimate, select

BANK_CHECKS = [
    # key, apartment, bank valuation (USD)
    ("sab", Subject(80, 5, 5, "old", "old", no_elevator=True, exclude_ids={24739853, 24642375}), 105_000),
    ("chu", Subject(66, 2, 2, "old", "old"), 100_000),
    # Renovated when the building opened ~10 years ago: "old", although the listing says renovated
    ("vake", Subject(111, 7, 14, "new", "old", street_id=22087, exclude_ids={26921751}), 285_000),
]


@pytest.mark.parametrize("key,subject,bank", BANK_CHECKS, ids=[c[0] for c in BANK_CHECKS])
def test_bank_appraisal_within_8_percent(live, key, subject, bank):
    result = estimate(live[key], subject)
    assert result["comparables_used"] >= 8 and result["confidence"] in ("high", "medium", "low")
    assert abs(result["bank_appraisal"] / bank - 1) <= 0.08


def test_three_prices_in_order(live):
    r = estimate(live["vake"], BANK_CHECKS[2][1])
    assert r["liquidation"][1] < r["likely_sale"][0] < r["likely_sale"][1] < r["bank_appraisal"]
    assert r["likely_sale"][0] <= 265_000 <= r["likely_sale"][1]  # the seller asks $265,000


def test_the_subjects_own_listing_and_typos_are_excluded(live):
    _, excluded = select(live["vake"], BANK_CHECKS[2][1])
    reasons = dict(excluded)
    assert reasons[26921751] == "the subject's own listing"
    assert reasons[26944337].startswith("price is a typo")  # $2,200 for 99 m2


def test_one_flat_posted_many_times_counts_once(live):
    # A 64 m2 flat on floor 2/10 at $95,000 was posted 12 times in Chugureti, under 3 street IDs
    comparables, _ = select(live["chu"], BANK_CHECKS[1][1])
    copies = [c for c in comparables if c["area"] == 64 and c["floor"] == 2 and c["total_floors"] == 10]
    assert len(copies) == 1


def test_renovation_is_added_in_dollars_not_percent():
    # A white-frame flat at $4,000/m2 compared with a renovated subject: +$400/m2, not +25%
    flat = {"id": 1, "area": 100, "floor": 3, "total_floors": 10, "status_id": 2, "street_id": 1,
            "price": {"2": {"price_total": 400_000, "price_square": 4000}}, "condition_id": 5}
    r = estimate([flat], Subject(100, 3, 10, "new", "new"))
    assert r["comparables"][0]["adjusted_usd_m2"] == 4400


def _flat(area, room=None, bedroom=None, per_m2=2000):
    return {"id": 1, "area": area, "floor": 3, "total_floors": 10, "status_id": 2, "street_id": 1,
            "room": room, "bedroom": bedroom, "condition_id": 1,
            "price": {"2": {"price_total": per_m2 * area, "price_square": per_m2}}}


def test_a_smaller_comparable_is_brought_down_to_a_bigger_subject():
    # New building: each doubling of m2 lowers $/m2 by 8.9%, so 100 m2 against 130 m2 loses about 3.5%
    r = estimate([_flat(100)], Subject(130, 3, 10, "new", "new"))
    assert 1925 <= r["comparables"][0]["adjusted_usd_m2"] <= 1935


def test_studios_get_no_correction_since_16_dec():
    # The studio factor 0.97 was removed (the user, 16 Dec 2026: no gain on the learning flats)
    one_bedroom = Subject(60, 3, 10, "new", "new", rooms=2, bedrooms=1)
    studio = _flat(60, room="1", bedroom="1")  # search results give counts as text
    assert estimate([studio], one_bedroom)["comparables"][0]["adjusted_usd_m2"] == 2000
    # Rooms unknown: no studio correction either way
    assert estimate([studio], Subject(60, 3, 10, "new", "new"))["comparables"][0]["adjusted_usd_m2"] == 2000


def test_a_first_floor_is_cut_once_not_twice():
    # Same $2,000/m2 comparable on a middle floor: a first-floor subject gets the market's -7% on the asking level
    # and no extra bank cut on top (BANK_FIRST_FLOOR off since 11 Dec 2026: it doubled the cut by kind)
    middle = estimate([_flat(60)], Subject(60, 3, 10, "new", "new"))
    first = estimate([_flat(60)], Subject(60, 1, 10, "new", "new"))
    assert first["asking_level_usd_m2"] == round(2000 * 0.93)
    assert first["bank_appraisal"] == round(2000 * 0.93 * 60 * 0.94, -3)
    assert middle["bank_appraisal"] == round(2000 * 60 * 0.94, -3)


def test_an_old_building_gets_the_lower_bank_factor():
    # The user's 0.92 for old flats (15 Dec 2026); new buildings keep 0.94. Same $2,000/m2 ad, same 60 m2 flat
    from apartment_estimator.estimate import APPRAISAL_FACTOR, APPRAISAL_FACTOR_OLD
    assert (APPRAISAL_FACTOR, APPRAISAL_FACTOR_OLD) == (0.94, 0.92)
    new = estimate([_flat(60)], Subject(60, 3, 10, "new", "new"))
    old = estimate([{**_flat(60), "status_id": 1}], Subject(60, 3, 10, "old", "new"))
    assert new["asking_level_usd_m2"] == old["asking_level_usd_m2"] == 2000
    assert new["bank_appraisal"] == round(2000 * 60 * 0.94, -3)
    assert old["bank_appraisal"] == round(2000 * 60 * 0.92, -3)
    assert old["comparables_spread"] == [round(2000 * 60 * 0.92, -3)] * 2


def test_an_attic_or_half_basement_flat_is_priced_below_its_floor():
    from apartment_estimator.estimate import ATTIC_FACTOR, HALF_BASEMENT_FACTOR
    flat = {"id": 10, "area": 60, "floor": 3, "total_floors": 10, "status_id": 2, "street_id": 1, "condition_id": 1,
            "price": {"2": {"price_total": 120000, "price_square": 2000}}}
    top = estimate([flat], Subject(60, 10, 10, "new", "new"))
    attic = estimate([flat], Subject(60, 10, 10, "new", "new", attic=True))
    first = estimate([flat], Subject(60, 1, 10, "new", "new"))
    low = estimate([flat], Subject(60, 1, 10, "new", "new", half_basement=True))
    assert attic["neighbourhood_level_usd_m2"] == round(2000 * ATTIC_FACTOR) < top["neighbourhood_level_usd_m2"]
    walk_up = estimate([flat], Subject(60, 10, 10, "new", "new", attic=True, no_elevator=True))
    assert walk_up["neighbourhood_level_usd_m2"] == attic["neighbourhood_level_usd_m2"]  # one cut, not three
    assert low["neighbourhood_level_usd_m2"] == round(first["neighbourhood_level_usd_m2"] * HALF_BASEMENT_FACTOR)


def test_no_balcony_lowers_a_new_flat_above_the_first_floor_only():
    from apartment_estimator.estimate import NO_BALCONY_FACTOR, no_balcony_factor
    flat = {"id": 10, "area": 60, "floor": 3, "total_floors": 10, "status_id": 2, "street_id": 1, "condition_id": 1,
            "price": {"2": {"price_total": 120000, "price_square": 2000}}}
    base = estimate([flat], Subject(60, 3, 10, "new", "new"))
    none = estimate([flat], Subject(60, 3, 10, "new", "new", balcony=False))
    has = estimate([flat], Subject(60, 3, 10, "new", "new", balcony=True))
    assert none["neighbourhood_level_usd_m2"] == round(base["neighbourhood_level_usd_m2"] * NO_BALCONY_FACTOR)
    assert none["no_balcony_factor"] == NO_BALCONY_FACTOR and has["no_balcony_factor"] == 1.0
    assert has["neighbourhood_level_usd_m2"] == base["neighbourhood_level_usd_m2"]
    for subject in (Subject(60, 3, 10, "old", "new", balcony=False), Subject(60, 1, 10, "new", "new", balcony=False),
                    Subject(60, 1, 10, "new", "new", balcony=False, half_basement=True)):
        assert no_balcony_factor(subject) == 1.0


def test_a_first_floor_is_priced_by_its_kind(monkeypatch):
    from apartment_estimator import estimate as E
    monkeypatch.setattr(E, "FIRST_FLOOR_KINDS", {"italian_yard": {"old": 0.87, "new": 0.9}})
    flat = {"id": 10, "area": 60, "floor": 3, "total_floors": 10, "status_id": 1, "street_id": 1, "condition_id": 1,
            "price": {"2": {"price_total": 120000, "price_square": 2000}}}
    yard = E.estimate([flat], Subject(60, 1, 10, "old", "new", first_floor="italian_yard"))
    unknown = E.estimate([flat], Subject(60, 1, 3, "old", "new", first_floor="something else"))
    upstairs = E.estimate([flat], Subject(60, 3, 10, "old", "new", first_floor="italian_yard"))
    assert yard["neighbourhood_level_usd_m2"] == 2000 * 0.87
    assert unknown["neighbourhood_level_usd_m2"] == round(2000 * E.MARKET_FIRST_FLOOR)
    assert upstairs["neighbourhood_level_usd_m2"] == 2000  # the kind counts only on a first floor
    # A comparable first floor its text calls an Italian yard is lifted by its own factor, not the ordinary one
    comp = {**flat, "floor": 1, "first_floor_kind": "italian_yard"}
    assert E.estimate([comp], Subject(60, 3, 10, "old", "new"))["neighbourhood_level_usd_m2"] == round(2000 / 0.87)
    # The kind from the text and photos: an Italian yard first, then darkness, own garden, brightness
    assert E.first_floor_kind({"private_outdoor": True}, {"light": "dark"}) == "dark"
    assert E.first_floor_kind(None, {"italian_yard": "yes", "light": "dark"}) == "italian_yard"
    assert E.first_floor_kind({}, {"light": "unclear"}) is None
    assert E.first_floor_kind({}, {"light": "normal"}) == "normal"
    assert E.first_floor_kind({"private_outdoor": True}, {"private_outdoor": "no", "light": "normal"}) == "normal"
    assert E.first_floor_kind(None, {"private_outdoor": "yes", "light": "normal"}) == "own_garden"


def test_a_black_frame_is_priced_from_black_frames_when_there_are_enough():
    from apartment_estimator import estimate as E
    def flat(i, cond, usd_m2):  # each a different flat (size), so none is dropped as a repost
        area = 52 + i % 100
        return {"id": i, "area": area, "floor": 3, "total_floors": 10, "status_id": 2, "street_id": 1, "condition_id": cond,
                "price": {"2": {"price_total": usd_m2 * area, "price_square": usd_m2}}}
    black = [flat(i, 6, 1000 + i) for i in range(8)]
    renovated = [flat(100 + i, 1, 2000 + i) for i in range(8)]
    r = E.estimate(black + renovated, Subject(60, 3, 10, "new", "black_frame"))
    assert r["comparables_used"] == 8 and r["neighbourhood_level_usd_m2"] < 1100
    # Too few black frames: every condition, adjusted for renovation
    r = E.estimate(black[:5] + renovated, Subject(60, 3, 10, "new", "black_frame"))
    assert r["comparables_used"] == 13
    # Other conditions are not restricted
    assert E.estimate(black + renovated, Subject(60, 3, 10, "new", "modern"))["comparables_used"] == 16


def test_a_first_floor_in_a_soviet_block_gets_at_least_its_own_cut():
    from apartment_estimator import estimate as E
    f = lambda floors, building="old", floor=1, **kw: E.subject_floor_factor(Subject(60, floor, floors, building, "new", **kw))
    assert f(9, first_floor="normal") == f(5) == E.SOVIET_FIRST_FLOOR
    assert f(9, first_floor="low_quality") == 0.89  # a deeper cut by its kind stays
    # a low old house is not a Soviet block; "normal" is an ordinary first floor since 16 Dec 2026 (was 0.98 / 0.92)
    assert f(2, first_floor="normal") == f(9, "new", first_floor="normal") == E.MARKET_FIRST_FLOOR
    assert f(9, floor=3) == 1.0


def test_a_soviet_duplex_is_cut_and_a_luxury_top_floor_is_not():
    from apartment_estimator import estimate as E
    f = lambda *a, **kw: Subject(200, *a, "new", **kw)
    assert E.duplex_factor(f(8, 9, "old", duplex=True)) == E.DUPLEX_FACTOR
    assert E.duplex_factor(f(8, 9, "new", duplex=True)) == E.duplex_factor(f(1, 2, "old", duplex=True)) == 1.0
    own = f(11, 11, "new", building_class="business", exclusive_floor=True)
    assert E.subject_floor_factor(own) == 1.0 and E.subject_class(own) == "premium"
    plain = f(11, 11, "new", building_class="business")  # an ordinary top floor, whatever the ad calls it
    assert E.subject_floor_factor(plain) == 0.97 and E.subject_class(plain) == "business"
    assert E.subject_class(f(11, 11, "new", building_class="economy", exclusive_floor=True)) == "economy"


def test_a_low_quality_first_floor_is_read_from_the_photos():
    from apartment_estimator.estimate import first_floor_kind
    worn = {"window_size": "small", "finish": "low", "light": "normal"}
    assert first_floor_kind(None, worn, "old") == "low_quality"
    assert first_floor_kind(None, {"window_bars": "yes", "light": "normal"}, "old") == "normal"  # one sign is not enough
    assert first_floor_kind(None, {"window_size": "small"}, "new") == "low_quality"
    assert first_floor_kind({"italian_yard": True}, worn, "old") == "run_down_yard"
    assert first_floor_kind({"italian_yard": True}, {"window_size": "small"}, "old") == "italian_yard"
    rooms = lambda small, ordinary, large: {"window_size": "large", "light": "normal", "windows": {
        "rooms_small_or_high": small, "rooms_ordinary": ordinary, "rooms_large": large}}
    assert first_floor_kind(None, rooms(2, 0, 1), "new") == "low_quality"  # apt_110: only the living room is bright
    assert first_floor_kind(None, rooms(1, 1, 1), "new") == first_floor_kind(None, rooms(0, 0, 0), "new") == "normal"


def test_a_big_terrace_and_an_extension_count_for_less():
    from apartment_estimator import estimate as E
    f = lambda area, building="new", floors=9, **kw: Subject(area, 5, floors, building, "new", **kw)
    assert E.terrace_factor(f(97)) == E.terrace_factor(f(60, outdoor_m2=10)) == E.terrace_factor(f(97, "old", outdoor_m2=36)) == 1.0
    # since 16 Dec 2026 the cut starts at 30% of the area: 25% is free, 36 of 97 m2 (37%) is cut
    assert E.terrace_factor(f(60, outdoor_m2=15)) == 1.0
    assert 0.93 < E.terrace_factor(f(97, outdoor_m2=36)) < 0.95
    assert E.extension_factor(f(96, "old", 6, extension=True)) == E.EXTENSION_FACTOR
    assert E.extension_factor(f(96, "old", 2, extension=True)) == E.extension_factor(f(96, extension=True)) == 1.0


def test_one_flat_posted_four_times_is_one_flat_of_its_complex():
    from apartment_estimator.complexes import _once
    post = lambda i, area, floor, usd: [i, 39, i, area, floor, 17, usd, 1.2, ""]
    assert len(_once([post(1, 65, 7, 125000), post(2, 65, 7, 123000), post(3, 65, 7, 125000), post(4, 65, 8, 125000)])) == 2


def test_every_quote_gets_a_confidence_and_says_why_it_is_not_high():
    from apartment_estimator import estimate as E
    def flat(i, usd_m2, street=1):  # floor 5: same floor and street as the subject would read as its repost
        area = 50 + i
        return {"id": i, "area": area, "floor": 5, "total_floors": 10, "status_id": 2, "street_id": street, "condition_id": 1,
                "price": {"2": {"price_total": usd_m2 * area, "price_square": usd_m2}}}
    many = [flat(i, 2000 + i) for i in range(20)]
    r = E.estimate(many, Subject(60, 3, 10, "new", "modern", street_id=1, photo_confidence="high"))
    codes = [p["code"] for p in r["confidence_problems"]]
    assert "few_comparables" not in codes and "comparables_disagree" not in codes and "no_same_street" not in codes
    assert all(p["why"] and p["would_help"] for p in r["confidence_problems"])
    few = E.estimate(many[:5], Subject(60, 3, 10, "new", "white_frame", street_id=7, photo_confidence="none"))
    codes = [p["code"] for p in few["confidence_problems"]]
    assert few["confidence"] == "low"
    assert {"few_comparables", "no_same_street", "renovation_unclear", "frame"} <= set(codes)


def test_owner_facts_are_kept_and_commercial_status_lowers_the_confidence():
    from apartment_estimator import estimate as E
    def flat(i, usd_m2):
        area = 50 + i
        return {"id": i, "area": area, "floor": 5, "total_floors": 10, "status_id": 2, "street_id": 1, "condition_id": 1,
                "price": {"2": {"price_total": usd_m2 * area, "price_square": usd_m2}}}
    many = [flat(i, 2000 + i) for i in range(20)]
    plain = E.estimate(many, Subject(60, 3, 10, "new", "modern", street_id=1, photo_confidence="high"))
    owner = E.estimate(many, Subject(60, 3, 10, "new", "modern", street_id=1, photo_confidence="high",
                                     build_year=2020, legal_status="commercial", balcony=False))
    assert owner["owner_facts"] == {"build_year": 2020, "legal_status": "commercial", "balcony": False,
                                    "house_number": None}
    assert abs(owner["asking_level_usd_m2"] - plain["asking_level_usd_m2"] * E.NO_BALCONY_FACTOR) <= 1  # only no balcony
    year_status = E.estimate(many, Subject(60, 3, 10, "new", "modern", street_id=1, photo_confidence="high",
                                           build_year=2020, legal_status="commercial"))
    assert year_status["bank_appraisal"] == plain["bank_appraisal"]  # saved, not priced
    assert "commercial_status" in [p["code"] for p in owner["confidence_problems"]]
    assert len(owner["confidence_problems"]) == len(plain["confidence_problems"]) + 1


def test_a_house_number_identifies_the_building_and_raises_the_confidence():
    from apartment_estimator import estimate as E
    def flat(i, usd_m2):
        area = 50 + i
        return {"id": i, "area": area, "floor": 5, "total_floors": 10, "status_id": 2, "street_id": 1, "condition_id": 1,
                "price": {"2": {"price_total": usd_m2 * area, "price_square": usd_m2}}}
    many = [flat(i, 2000 + i) for i in range(20)]
    unknown = E.estimate(many, Subject(60, 3, 10, "new", "modern", street_id=1, photo_confidence="high"))
    known = E.estimate(many, Subject(60, 3, 10, "new", "modern", street_id=1, photo_confidence="high", house_number="5"))
    assert "building_unidentified" in [p["code"] for p in unknown["confidence_problems"]]
    assert "building_unidentified" not in [p["code"] for p in known["confidence_problems"]]
    assert known["bank_appraisal"] == unknown["bank_appraisal"]


def test_a_new_building_is_priced_by_its_class_against_the_mix():
    from apartment_estimator import estimate as E
    def flat(i, usd_m2, cls=None):
        return {"id": i, "area": 60, "floor": 2 + i % 7, "total_floors": 10 + i, "status_id": 2, "street_id": i,
                "condition_id": 1, "price": {"2": {"price_total": usd_m2 * 60, "price_square": usd_m2}},
                "building_class": cls}
    comps = [flat(i, 2000) for i in range(10)]
    subject = dict(area=60, floor=3, total_floors=10, building="new", condition="new")
    plain = E.estimate(comps, Subject(**subject))["neighbourhood_level_usd_m2"]
    assert plain == 2000
    for cls, k in E.CLASS_FACTOR.items():
        got = E.estimate(comps, Subject(**subject, building_era="2000-2012", building_class=cls))
        assert got["neighbourhood_level_usd_m2"] == round(2000 * k)
    assert E.estimate(comps, Subject(**subject, building_class="comfort"))["neighbourhood_level_usd_m2"] == 2000
    # economy has no factor since 16 Dec 2026 (the user): an economy comparable counts as it asks
    mixed = comps[:5] + [flat(100 + i, 1860, "economy") for i in range(5)]
    assert E.estimate(mixed, Subject(**subject, building_class="comfort"))["neighbourhood_level_usd_m2"] == 1930
    old_building = {**subject, "building": "old"}  # a Soviet building: no class factor
    assert E.adjust(comps[0], Subject(**old_building, building_class="economy")) == E.adjust(comps[0], Subject(**old_building))


def test_a_known_street_with_few_listings_is_not_called_unknown():
    """apt_008 (11 Dec 2026): the address was found (Giga Lortkipanidze Street 16/3) and its street priced from 13
    listings, yet the quote said "street unknown" and asked for the exact address."""
    from apartment_estimator.estimate import quote_confidence
    used = [2000 + 10 * i for i in range(30)]
    known = Subject(75, 1, 2, "old", "old", street_id=1918, house_number="16/3", photo_confidence="high")
    _, problems = quote_confidence(known, used, 3, {"factor": 1.05, "listings": 13})
    codes = {p["code"]: p for p in problems}
    assert "street_unknown" not in codes and "street_thin" in codes
    assert "13 listings" in codes["street_thin"]["why"] and "address" not in codes["street_thin"]["would_help"]
    _, problems = quote_confidence(known, used, 3, None)  # known street, none of its listings in the crawl
    assert [p["code"] for p in problems] == ["street_thin"]
    nowhere = Subject(75, 1, 2, "old", "old", house_number="16/3", photo_confidence="high")
    _, problems = quote_confidence(nowhere, used, 0, None)
    assert [p["code"] for p in problems] == ["street_unknown"]
    _, problems = quote_confidence(known, used, 3, {"factor": 1.05, "listings": 25})
    assert problems == []


def test_a_2013_2019_building_is_priced_up_on_the_subject_only():
    from apartment_estimator.estimate import SUBJECT_ERA_FACTOR
    flat = {"id": 10, "area": 60, "floor": 3, "total_floors": 10, "status_id": 2, "street_id": 1, "condition_id": 1,
            "price": {"2": {"price_total": 120000, "price_square": 2000}}, "era": "2013-2019"}
    plain = estimate([flat], Subject(60, 3, 10, "new", "new", building_era="2020 or later"))
    mid = estimate([flat], Subject(60, 3, 10, "new", "new", building_era="2013-2019"))
    assert mid["asking_level_usd_m2"] == round(plain["asking_level_usd_m2"] * SUBJECT_ERA_FACTOR["2013-2019"])


def _priced(i, status_id, per_m2):
    return {"id": i, "area": 60 + i / 10, "floor": 3, "total_floors": 10, "status_id": status_id, "street_id": 1,
            "condition_id": 1, "price": {"2": {"price_total": per_m2 * 60 + i, "price_square": per_m2}}}


def test_a_poor_quality_new_building_is_priced_halfway_to_old_buildings():
    from apartment_estimator.tools import poor_build_factor
    subject = Subject(60, 3, 10, "new", "new")
    listings = [_priced(i, 2, 2000) for i in range(1, 6)] + [_priced(i, 1, 1400) for i in range(11, 16)]
    new = estimate(listings, subject)
    old = estimate(listings, Subject(60, 3, 10, "old", "new"))
    factor = poor_build_factor(listings, subject, new)
    assert old["asking_level_usd_m2"] < new["asking_level_usd_m2"] * factor < new["asking_level_usd_m2"]
    assert factor == pytest.approx((old["asking_level_usd_m2"] / new["asking_level_usd_m2"]) ** 0.5)


def test_a_poor_quality_new_building_never_goes_up_and_needs_old_buildings():
    from apartment_estimator.tools import poor_build_factor
    subject = Subject(60, 3, 10, "new", "new")
    news = [_priced(i, 2, 1400) for i in range(1, 6)]
    dear_old = [_priced(i, 1, 2000) for i in range(11, 16)]
    assert poor_build_factor(news + dear_old, subject, estimate(news + dear_old, subject)) == 1.0
    assert poor_build_factor(news, subject, estimate(news, subject)) is None


def test_place_in_level_moves_the_renovation_half_a_step():
    from apartment_estimator import estimate as E

    def worth(condition, place=None):
        return E.subject_renovation(E.Subject(area=60, floor=3, total_floors=9, building="new", condition=condition,
                                              renovation_place=place))
    assert worth("modern") == worth("new") == 0
    assert worth("modern", "strong end") == 75 and worth("modern", "weak end") == -50
    assert worth("standard", "strong end") == -50 and worth("old", "strong end") == -150
    assert worth("premium", "strong end") == 150  # nothing above it
    assert worth("white_frame", "strong end") == -400  # frames have no ends


def test_two_ads_far_apart_give_a_low_confidence_price_not_a_crash():
    from apartment_estimator import estimate as E
    from apartment_estimator.tools import poor_build_factor
    def flat(i, usd_m2, status=2):
        return {"id": i, "area": 60, "floor": 4 + i % 5, "total_floors": 10, "status_id": status, "street_id": i,
                "condition_id": 1, "price": {"2": {"price_total": usd_m2 * 60, "price_square": usd_m2}}}
    subject = Subject(60, 3, 10, "new", "new", photo_confidence="high")
    r = E.estimate([flat(1, 1000), flat(2, 2400)], subject)
    assert r["ok"] and r["ads_far_apart"] and r["confidence"] == "low"
    assert r["comparables_used"] == 2 and r["neighbourhood_level_usd_m2"] == 1700
    assert not any(c["outlier"] for c in r["comparables"])
    assert r["comparables_spread"] == [round(x * 60 * E.APPRAISAL_FACTOR, -3) for x in (1000, 2400)]
    # Ads that agree still leave the odd one out
    near = E.estimate([flat(1, 1900), flat(2, 2000), flat(3, 2100), flat(4, 9000)], subject)
    assert not near["ads_far_apart"] and near["comparables_used"] == 3
    # A poor build is still not priced from old flats that disagree this much
    news = [flat(i, 2000 + i) for i in range(10, 16)]
    assert poor_build_factor(news + [flat(1, 700, 1), flat(2, 1900, 1)], subject, E.estimate(news, subject)) is None


def test_the_category_looks_set_the_renovation_of_a_finished_flat(monkeypatch):
    from apartment_estimator import estimate as E

    def worth(condition, looks=None, place=None):
        return E.subject_renovation(E.Subject(area=60, floor=3, total_floors=9, building="new", condition=condition,
                                              renovation_place=place, renovation_looks=looks))
    assert worth("modern", [4, 4, 4]) == -100 and worth("standard", [5]) == 0 and worth("modern", [6, 6, 6]) == 100
    assert worth("modern", [4, 4, 5]) == pytest.approx(-200 / 3)  # the mean of the looks
    assert worth("old", [2]) == -200 and worth("ruined", [0]) == -550
    assert worth("white_frame", [1]) == -400 and worth("in_progress", [4]) == -300  # unfinished: by its level
    assert worth("modern", None, "weak end") == worth("modern", [], "weak end") == -50  # no answer: the old way
    monkeypatch.setattr(E, "USE_CATEGORIES", False)
    assert worth("modern", [4, 4, 4]) == 0


def test_the_price_per_m2_stops_rising_under_45_m2(monkeypatch):
    from apartment_estimator import estimate as E

    def level(area):
        return E.adjust(_flat(45), Subject(area, 3, 10, "new", "new"))
    assert level(30) == level(45) == pytest.approx(2000)
    assert level(60) < level(45)
    monkeypatch.setattr(E, "SMALL_FLAT_M2", 0)
    assert level(30) > level(45)


def test_a_low_class_pre_1921_house_is_cut_by_area_and_renovation():
    from apartment_estimator import estimate as E

    def cut(house_class, urban_id=67, looks=(3, 3, 3), building="old", floors=2, condition="old"):
        return E.house_class_factor(E.Subject(area=80, floor=2, total_floors=floors, building=building, condition=condition,
                                              urban_id=urban_id, house_class=house_class, renovation_looks=list(looks) or None))
    assert cut("low") == 0.927                       # Sololaki, not renovated
    assert cut("low", looks=(4, 4, 5)) == 0.978      # renovated (mean category 4 or more)
    assert cut("low", looks=(4, 3, 4)) == 0.927      # mean 3.7: not renovated
    assert cut("low", urban_id=1) == 0.963 and cut("low", urban_id=1, looks=(5,)) == 0.992  # outside the old centre
    assert cut("low", looks=(), condition="new") == 0.978  # no photo category: the condition decides
    assert cut("high") == cut(None) == 1.0           # only low class is cut
    assert cut("low", building="new") == cut("low", floors=9) == 1.0  # never a new building or a tall block


def test_the_house_class_line_gives_the_class_only_for_a_pre_1921_house():
    from apartment_estimator import photos
    assert photos.house_class_line({"pre_1921": "yes", "build_class": "low", "evidence": "normal ceilings"}).endswith(
        "house_class: low")
    assert "not a pre-1921 house" in photos.house_class_line({"pre_1921": "no", "build_class": None})
    assert "house_class:" not in photos.house_class_line(None)


def test_the_ads_words_decide_before_the_photos_whether_a_house_is_pre_1921():
    from apartment_estimator import estimate as E
    low = {"pre_1921": "yes", "build_class": "low"}
    assert E.pre_1921_class(low, 3, tag="ხრუშჩოვის") is None            # a Khrushchev block (new_062)
    assert E.pre_1921_class(low, 3, tag="არასტანდარტული") is None        # Saburtalo, words say nothing (new_046)
    assert E.pre_1921_class(low, 66, tag="არასტანდარტული") == "low"      # Mtatsminda: the photos decide
    assert E.pre_1921_class(low, 3, tag="Italian") == "low"              # an Italian yard anywhere
    assert E.pre_1921_class(low, 66, text="ხრუშჩოვის პროექტი") is None   # the text names a Soviet project
    assert E.pre_1921_class(low, 3, tag="City", text="იტალიური ეზოს ბინა") == "low"  # the text wins over the tag
    assert E.pre_1921_class(low, 66, tag="City") is None
    assert E.pre_1921_class(low, 66, text="in the city center") == "low"  # "city" alone is not a project
    assert E.pre_1921_class(None, 66) is None


def test_an_ss_ge_street_name_finds_its_myhome_street():
    from apartment_estimator import streets
    if not streets.table()["names"]:
        pytest.skip("no street table")
    assert streets.match(47, "ო.ლორთქიფანიძის ქ.")["name"] == "ლორთქიფანიძე ო"      # O., not M. Lortkipanidze
    assert streets.match(66, "ალ. ჭავჭავაძის ქ.")["name"] == "ჭავჭავაძე ა"           # genitive against nominative
    assert streets.match(47, "II კვარტალი - ვაჟა ფშაველა")["name"] == "ვაჟა ფშაველა ii კვარტ"  # the quarter's number
    assert streets.match(6, "XI მიკრორაიონი, I კვარტალი - თემქა 20ა")["name"] == "თემქა xi მ რ i კვარტ"
    assert streets.match(38, "ი.ჭავჭავაძის გამზ. 37")["name"] == "chavchavadze i"    # Latin initial i, not Roman I
    assert streets.match(38, "თამარაშვილის ქ. (ვაკე) 13ი")["street_id"]               # a note after the surname
    assert streets.match(47, "ქავთარაძის ქ. 19")["how"] == "matched"
    assert streets.match(47, "Qwertyuiop Street")["street_id"] is None


def test_a_basement_inside_the_listed_area_counts_for_less():
    # The user, 16 Dec 2026: a basement counted in the listed m2 is priced at BASEMENT_WEIGHT of a living m2
    from apartment_estimator import estimate as E
    f = lambda area, **kw: Subject(area, 3, 9, "old", "new", **kw)
    assert E.basement_factor(f(80)) == E.basement_factor(f(80, basement_m2=80)) == 1.0
    assert abs(E.basement_factor(f(100, basement_m2=20)) - (1 - (1 - E.BASEMENT_WEIGHT) * 0.2)) < 1e-9


def test_the_street_decides_the_neighbourhood(monkeypatch):
    from apartment_estimator import streets
    # the address fits one street, filed under neighbourhood 2 in every ad; the ad says neighbourhood 1
    monkeypatch.setattr(streets, "_fits", lambda a: [(2, (2, False), 0, 77, "ვაჟა-ფშაველას ii შეს")])
    monkeypatch.setattr(streets, "_market_counts", lambda: {(2, 77): 40})
    monkeypatch.setattr(streets, "table", lambda: {"streets": {}, "names": {}, "districts": {"1": "A", "2": "A", "3": "B"}})
    assert streets.street_home(1, "ვაჟა-ფშაველას II შეს.")[:2] == (2, 77)
    # never into another district, and the listed neighbourhood keeps a flat whose street it holds
    monkeypatch.setattr(streets, "table", lambda: {"streets": {}, "names": {}, "districts": {"1": "B", "2": "A"}})
    assert streets.street_home(1, "ვაჟა-ფშაველას II შეს.") is None
    monkeypatch.setattr(streets, "table", lambda: {"streets": {}, "names": {}, "districts": {"1": "A", "2": "A"}})
    monkeypatch.setattr(streets, "_fits", lambda a: [(2, (2, False), 0, 77, "x"), (1, (2, False), 0, 78, "x")])
    monkeypatch.setattr(streets, "_market_counts", lambda: {(2, 77): 40, (1, 78): 3})
    assert streets.street_home(1, "x") is None


def test_the_photo_grades_decide_the_renovation_label():
    from apartment_estimator import estimate as E
    assert E.grade_level([4, 4, 4]) == "standard"
    assert E.grade_level([4, 5, 5]) == "modern"
    assert E.grade_level([6, 6, 5]) == "premium"
    assert E.grade_level([]) is None

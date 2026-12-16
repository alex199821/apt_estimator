# The valuation form (apartment_estimator.web): reading the typed facts, finding the street, and what it asks next.
# No network: the quote itself is tools.estimate_price, tested elsewhere.
import pytest

from apartment_estimator import web

FORM = {"neighbourhood": "46", "street": "Datuashvili Street", "area": "76", "floor": "2", "total_floors": "7",
        "building": "new", "condition": "5", "lift": "yes"}


def test_the_form_becomes_estimate_arguments():
    f = web.read_form(FORM | {"area": "76,5", "balcony": "no", "legal_status": "commercial", "attic": "on"})
    assert f["area"] == 76.5 and f["floor"] == 2 and f["balcony"] is False and f["legal_status"] == "commercial"
    assert f["attic"] is True and f["no_elevator"] is False and f["first_floor"] is None and f["rooms"] is None


@pytest.mark.parametrize("change,message", [
    ({"area": ""}, "area is needed"), ({"floor": "9"}, "above the building"), ({"condition": "nice"}, "condition"),
    ({"floor": "2.5"}, "whole number"), ({"neighbourhood": "999"}, "neighbourhood"),
])
def test_the_form_says_what_is_wrong(change, message):
    with pytest.raises(ValueError, match=message):
        web.read_form(FORM | change)


def test_a_street_typed_in_english_is_found_by_its_surname():
    where = web.resolve_street(46, "Paata Datuashvili St")
    assert where["status"] == "found" and where["street_id"] == 10123


def test_a_typo_resolves_or_gets_suggestions_that_resolve():
    # Vake's Abashidze is stored in Georgian: აბაშიძე ი. One letter off is the same surname (streets._same_surname)
    right = web.resolve_street(38, "abashidze i")
    assert right["status"] == "found"
    assert web.resolve_street(38, "Abashadze")["street_id"] == right["street_id"]
    where = web.resolve_street(38, "Abshidz")  # too far off: suggestions
    assert where["status"] == "unknown" and "abashidze i" in where["suggestions"]


def test_an_unknown_street_comes_back_as_a_question():
    where = web.resolve_street(46, "Qwertyuiop Street")
    assert where["status"] == "unknown"
    asks = web.questions(web.read_form(FORM | {"street": "Qwertyuiop Street"}), where, {})
    assert asks[0]["field"] == "street"


def test_it_asks_each_missing_fact_once():
    f = web.read_form(FORM | {"floor": "1"})
    problems = {"confidence_problems": [
        {"code": "no_same_street", "why": "no comparable flat on the same street", "would_help": "the exact address"},
        {"code": "few_comparables", "why": "only 9 comparable flats nearby", "would_help": "the exact address"}]}
    asks = web.questions(f, {"status": "found"}, problems)
    fields = [q["field"] for q in asks]
    assert fields.count("house_number") == 2  # both problems shown; the plain house-number question is not repeated
    assert len(fields) == len(set(fields)) + 1
    assert {"first_floor", "complex_name", "rooms", "house_number", "build_year", "legal_status", "balcony"} <= set(fields)
    assert fields.index("first_floor") < fields.index("build_year")  # the ones that change the price first


def test_a_category_picked_in_the_form_reaches_the_price():
    f = web.read_form(FORM | {"condition": "3"})
    assert f["condition"] == "old_livable" and f["renovation_looks"] == [3]
    f = web.read_form(FORM | {"condition": "white_frame"})
    assert f["condition"] == "white_frame" and f["renovation_looks"] is None

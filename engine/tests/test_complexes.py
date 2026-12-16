import pytest

from apartment_estimator import complexes, streets
from apartment_estimator.estimate import Subject, estimate

# listings: [id, urban, street, m2, floor, floors, $ total, price against the neighbourhood, text]
TABLE = {"brands": ["archi"],
         "complexes": {
             "lisiveranda": {"name": "Lisi Veranda", "listings": [
                 [1, 70, 5, 140, 2, 5, 400000, 1.50, "lisi veranda premium"],
                 [2, 70, 5, 160, 3, 5, 470000, 1.48, "lisi veranda"],
                 [3, 70, 5, 130, 4, 5, 380000, 1.52, "lisi veranda"],
                 [4, 70, 5, 150, 1, 5, 420000, 1.50, "lisi veranda garden"]]},
             "mixed": {"name": "Mixed", "listings": [
                 [11, 38, 7, 60, 2, 9, 150000, 1.20, ""], [12, 38, 7, 60, 3, 9, 150000, 1.60, ""],
                 [13, 38, 7, 60, 4, 9, 150000, 1.90, ""], [14, 38, 7, 60, 5, 9, 150000, 1.30, ""]]},
             "plain": {"name": "Plain", "listings": [
                 [21, 38, 7, 60, 2, 9, 120000, 1.05, ""], [22, 38, 7, 60, 3, 9, 120000, 1.04, ""],
                 [23, 38, 7, 60, 4, 9, 120000, 1.06, ""]]}},
         "spellings": {"lisiveranda": "lisiveranda", "mixed": "mixed", "plain": "plain", "filigreen": "plain"}}


@pytest.fixture(autouse=True)
def table(monkeypatch):
    monkeypatch.setattr(complexes, "table", lambda: TABLE)
    monkeypatch.setattr(streets, "table", lambda: {"streets": {}, "names": {}})


def test_a_complex_name_in_any_spelling_finds_its_complex():
    assert complexes.find("Lisi Veranda") == "lisiveranda"
    assert complexes.find("ლისი ვერანდა") == "lisiveranda"        # Georgian, transliterated
    assert complexes.find("LISI VERANDA 2") == "lisiveranda"      # block number dropped
    assert complexes.find("Filigree") == "plain"                  # a near spelling
    assert complexes.find("Archi") is None                        # a developer with many projects
    assert complexes.find("White Square") is None and complexes.find(None) is None


def test_names_of_different_complexes_stay_apart():
    assert complexes.same_name("filigreen", "filigree")
    assert not complexes.same_name("whitesquare", "filigreen")
    assert not complexes.same_name("axispalace", "axischavchavadze")


def test_a_premium_complex_is_blended_with_its_street():
    s = Subject(140, 3, 5, "new", "new", complex_name="Lisi Veranda")
    c = complexes.complex_level(s, {"level": 1.10})
    level = (4 * 1.50 + 5 * 1.10) / (4 + 5)                       # 4 agreeing listings, the street counts as 5
    assert c["applied"] and c["level"] == pytest.approx(level, abs=1e-4)
    assert c["factor"] == pytest.approx(level ** 0.75, abs=1e-4)


def test_listings_that_disagree_count_half():
    c = complexes.complex_level(Subject(60, 6, 9, "new", "new", complex_name="Mixed"))
    assert c["spread"] > complexes.COMPLEX_AGREE
    assert c["level"] == pytest.approx((2 * c["raw"] + 5 * 1.0) / (2 + 5), abs=1e-4)


def test_an_ordinary_complex_leaves_the_street_factor():
    c = complexes.complex_level(Subject(60, 6, 9, "new", "new", complex_name="Plain"))
    assert c["name"] == "Plain" and not c["applied"] and c["factor"] is None


def test_the_subjects_own_listing_and_reposts_never_set_its_complex_level():
    own = {"price": {"2": {"price_total": 471000}}, "comment": "another text"}
    s = Subject(160, 3, 5, "new", "new", complex_name="Lisi Veranda", exclude_ids={1}, own_listings=[own])
    c = complexes.complex_level(s)
    assert c["listings"] == 2                                     # 1 is its own, 2 a repost (same m2 and price)


def test_the_complex_factor_replaces_the_street_factor():
    flat = {"id": 10, "area": 140, "floor": 3, "total_floors": 5, "status_id": 2, "street_id": 6, "condition_id": 1,
            "price": {"2": {"price_total": 280000, "price_square": 2000}}}
    r = estimate([flat], Subject(140, 3, 5, "new", "new", urban_id=70, street_id=5, complex_name="Lisi Veranda"))
    assert r["complex"]["applied"] and r["neighbourhood_level_usd_m2"] == 2000
    assert r["asking_level_usd_m2"] == round(2000 * r["complex"]["factor"])
    plain = estimate([flat], Subject(140, 3, 5, "new", "new", urban_id=70, street_id=5))
    assert plain["complex"] is None and plain["asking_level_usd_m2"] == 2000


def test_a_complex_listed_under_another_name_is_found_by_developer_and_street(monkeypatch):
    # new_003 (16 Dec 2026): "Archi Central Park" at Tamarashvili St is listed as "Archi Tamarashvili"
    t = {"brands": ["archi"], "spellings": {}, "complexes": {
        "architamarashvili": {"name": "Archi Tamarashvili", "listings": [[1, 38, 22087, 58, 28, 29, 162400, 1.07, ""]]},
        "cityzencentralpark": {"name": "Cityzen Central Park", "listings": [[2, 38, 22087, 60, 5, 12, 150000, 1.1, ""]]},
        "axispalace": {"name": "Axis Palace", "listings": [[3, 47, 3148, 60, 5, 20, 150000, 1.1, ""]]},
        "axistowers": {"name": "Axis Towers", "listings": [[4, 47, 3148, 60, 5, 20, 150000, 1.1, ""]]}}}
    monkeypatch.setattr(complexes, "table", lambda: t)
    assert complexes.find("Archi Central Park") is None
    assert complexes.find_on_street("Archi Central Park", 38, 22087) == "architamarashvili"
    assert complexes.find_on_street("Archi Central Park", 38, 999) is None  # not on its street
    assert complexes.find_on_street("Axis Tsintsadze", 47, 3148) is None  # two Axis complexes there
    assert complexes.find_on_street("Archi Central Park", 38, None) is None

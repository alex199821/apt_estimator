import pytest

from apartment_estimator import streets
from apartment_estimator.estimate import Subject, estimate

# [listing id, m2, floor, floors, price against the neighbourhood]
TABLE = {"streets": {"38:7": [[1, 60, 2, 9, 1.20], [2, 80, 5, 9, 1.24], [3, 70, 3, 12, 1.16], [4, 55, 4, 9, 1.20],
                             [5, 90, 6, 9, 1.18]],
                     "38:8": [[6, 60, 2, 9, 0.80]]},
         "names": {"38|აბაშიძის": 7, "38|abashidze": 7}}


@pytest.fixture(autouse=True)
def table(monkeypatch):
    monkeypatch.setattr(streets, "table", lambda: TABLE)


def test_an_address_finds_its_street_in_either_spelling():
    assert streets.street_id_for(38, "აბაშიძის ქ. 12") == 7
    assert streets.street_id_for(38, "Abashidze Street 12") == 7
    assert streets.street_id_for(47, "Abashidze Street 12") is None  # another neighbourhood


def test_a_street_with_few_listings_stays_near_its_neighbourhood():
    rich = streets.street_level(38, 7, shrink=5, weight=1.0)    # 5 listings at a median of 1.20
    thin = streets.street_level(38, 8, shrink=5, weight=1.0)    # 1 listing at 0.80
    assert rich["level"] == pytest.approx((5 * 1.20 + 5) / 10, abs=1e-4)  # halfway to 1.0
    assert thin["level"] == pytest.approx((0.80 + 5) / 6, abs=1e-4)  # mostly the neighbourhood
    assert streets.street_level(38, 99) is None


def test_the_subjects_own_listing_and_look_alikes_never_set_its_street_level():
    # The subject (80 m2, floor 5 of 9) is listing 3; listing 2 looks like a repost of it (79-81 m2, same floor)
    s = Subject(80, 5, 9, "new", "new", exclude_ids={3})
    lv = streets.street_level(38, 7, s)
    assert lv["listings"] == 3                                  # 1, 4 and 5 only


def test_the_street_moves_the_neighbourhood_level():
    flat = {"id": 10, "area": 60, "floor": 3, "total_floors": 10, "status_id": 2, "street_id": 1, "condition_id": 1,
            "price": {"2": {"price_total": 120000, "price_square": 2000}}}
    plain = estimate([flat], Subject(60, 3, 10, "new", "new"))
    on_street = estimate([flat], Subject(60, 3, 10, "new", "new", street_id=7, urban_id=38))
    factor = on_street["street_level"]["factor"]
    assert factor > 1 and plain["street_level"] is None
    assert on_street["asking_level_usd_m2"] == round(2000 * factor)
    assert on_street["neighbourhood_level_usd_m2"] == 2000


def test_a_street_named_in_the_description_moves_the_flat_within_its_district(monkeypatch):
    # Saburtalo (47) lists Gelovani (299); Godziashvili (3384) is filed under Vashlijvari (39), same district;
    # Vake (38) is another district
    rows = [[i, 60, 2, 9, 1.0] for i in range(6)]
    t = {"streets": {"47:299": rows, "39:3384": rows, "1:5": rows},
         "names": {"47|მარშალ გელოვანის": 299, "39|გოძიაშვილი ვ": 3384, "1|abashidze": 5},
         "districts": {"47": "Vake-Saburtalo", "39": "Vake-Saburtalo", "1": "Old Tbilisi"}}
    monkeypatch.setattr(streets, "table", lambda: t)
    streets._by_key.cache_clear()
    assert streets.stated_street(47, 299, "მარშალი გელოვანი გამზირი 2", "Vaso Godziashvili Street") == (39, 3384)
    assert streets.stated_street(47, 299, "მარშალი გელოვანი გამზირი 2", "Marshal Gelovani Avenue") is None  # same street
    assert streets.stated_street(47, 299, "მარშალი გელოვანი გამზირი 2", "Abashidze Street") is None  # other district
    assert streets.stated_street(47, 299, "მარშალი გელოვანი გამზირი 2", "Vaso Godziashvili Street", min_listings=7) is None
    streets._by_key.cache_clear()

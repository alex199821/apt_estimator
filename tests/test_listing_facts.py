from apartment_estimator.listing_facts import reconcile

LISTED = {"neighbourhood": "Vedzisi", "area": 115, "floor": 6, "total_floors": 6, "building": "new", "rooms": 3,
          "bedrooms": 2}


def test_the_description_wins_where_it_contradicts_the_listing():
    fixed, changes = reconcile({**LISTED, "neighbourhood": "Vake", "building": "old"},
                               {"neighbourhood": "lisi lake", "building": "new", "total_floors": 9, "floor": 2})
    assert fixed["neighbourhood"] == "lisi lake" and fixed["building"] == "new"
    assert fixed["total_floors"] == 9 and fixed["floor"] == 2 and len(changes) == 4


def test_a_broad_name_for_the_same_district_is_no_contradiction():
    # "in Saburtalo" for a flat listed in Vedzisi (both Vake-Saburtalo on the site)
    assert reconcile(LISTED, {"neighbourhood": "saburtalo"}) == (LISTED, [])
    # but a broad name of another district is
    fixed, _ = reconcile(LISTED, {"neighbourhood": "isani"})
    assert fixed["neighbourhood"] == "isani"


def test_small_area_differences_and_impossible_floors_are_ignored():
    assert reconcile(LISTED, {"area": 114, "floor": 7}) == (LISTED, [])  # within 2%; floor above the top floor
    fixed, _ = reconcile(LISTED, {"area": 100})
    assert fixed["area"] == 100


def test_the_description_fills_what_the_listing_leaves_out():
    fixed, changes = reconcile({**LISTED, "building": None, "rooms": None}, {"building": "old", "rooms": 4})
    assert fixed["building"] == "old" and fixed["rooms"] == 4 and len(changes) == 2


def test_a_high_first_floor_keeps_the_listings_floor():
    # new_118 (16 Dec 2026): listed 2/5, "a high first floor ... below it are commercial spaces, a hotel"
    listed = {**LISTED, "floor": 2, "total_floors": 5}
    text = "ბინა გამოდგება როგორც საცხოვრებლად, არის მაღალი 1 სართული, ბინის დაბლა სართულზე არის კომერციული ფართები"
    assert reconcile(listed, {"floor": 1}, text) == (listed, [])
    assert reconcile(listed, {"floor": 1}, "as it is a high first floor")[0]["floor"] == 2
    fixed, _ = reconcile(listed, {"floor": 1}, "ბინა პირველ სართულზეა")  # an ordinary first floor still counts
    assert fixed["floor"] == 1

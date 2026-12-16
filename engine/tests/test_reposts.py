# Reposts of the subject by other agents, from real myhome.ge listings saved on 9 Dec 2026. Each pair is
# one flat listed twice; the repost must not be used as a comparable for the original.
import json
from pathlib import Path

import pytest

from apartment_estimator.estimate import Subject, repost_of_subject, why_not_comparable

L = json.loads((Path(__file__).parent / "data" / "reposts_2026-12-09.json").read_text(encoding="utf-8"))

PAIRS = [
    # original, repost, what makes them hard
    ("26823123", "26946781"),  # street in Georgian vs English, pins 9 km apart
    ("26616347", "26965422"),  # repost filed under another neighbourhood and a wrong street
    ("26616347", "26900599"),
    ("26616347", "26910860"),
    ("26616347", "26906926"),  # 89.7 vs 89 m2, description only in Georgian
    ("26384859", "26505351"),  # 90 vs 91 m2, repost never mentions the bank figure
    ("26892444", "26953191"),
    ("26892444", "26910747"),
    ("26217958", "26638530"),  # different street (Tsereteli Ave / Poti St)
    ("26627126", "26628134"),
]


def subject_from(listing):
    building = {1: "old", 2: "new"}.get(listing.get("status_id"), "new")
    return Subject(listing["area"], listing["floor"], listing["total_floors"], building, "new",
                   exclude_ids={listing["id"]}, own_listings=[listing])


@pytest.mark.parametrize("original,repost", PAIRS)
def test_repost_is_not_a_comparable(original, repost):
    reason = why_not_comparable(L[repost], subject_from(L[original]))
    assert reason and reason.startswith("repost of the subject")


def test_pins_are_never_used():
    original, repost = dict(L["26823123"]), dict(L["26946781"])
    repost["lat"], repost["lng"] = original.get("lat"), original.get("lng")  # same pin, nothing else alike
    repost.update(street_id=-1, address="Somewhere else 1", comment="Different text", price={"2": {"price_total": 1}})
    assert repost_of_subject(repost, subject_from(original)) is None


def test_other_floor_is_not_a_repost():
    original, other = L["26616347"], dict(L["26900599"])
    other["floor"] = original["floor"] + 1
    assert repost_of_subject(other, subject_from(original)) is None


def test_different_flat_same_size_is_kept():
    # Same size and floor, but another street, its own text and its own price: a real comparable
    a, b = L["26564943"], dict(L["26853250"])
    b.update(area=a["area"], floor=a["floor"], total_floors=a["total_floors"],
             price={"2": {"price_total": 95_000, "price_square": 950}})  # 14% dearer: its own price
    assert repost_of_subject(b, subject_from(a)) is None


def test_same_size_floor_and_price_is_a_repost():
    # On 9 Dec 2026 a repost got through: 64 m2 on floor 3/10 at $97,500, the subject 64 m2 3/10 at $97,000,
    # another street ID and its own text
    a, b = L["26564943"], dict(L["26853250"])
    b.update(area=a["area"] - 2.5, floor=a["floor"], total_floors=a["total_floors"],
             price={"2": {"price_total": 84_500, "price_square": 865}})
    assert repost_of_subject(b, subject_from(a)) == "same price"

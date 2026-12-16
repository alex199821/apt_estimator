# Parsing myhome.ge pages, with small pages built the way the site builds them (no network).
import json

import pytest

from apartment_estimator import myhome


def page(queries):
    data = {"props": {"pageProps": {"dehydratedState": {"queries": queries}}}}
    return f'<html><script id="__NEXT_DATA__" type="application/json">{json.dumps(data)}</script></html>'


def test_search_results_skip_the_developers_carousel():
    html = page([
        {"queryKey": ["statements", "list", {"query": {"owner_type": "developer"}}],
         "state": {"data": {"data": {"data": [{"id": 1}]}}}},
        {"queryKey": ["statements", "list", {"query": {"cities": "1"}}],
         "state": {"data": {"data": {"data": [{"id": 2}, {"id": 3}]}}}},
    ])
    assert [s["id"] for s in myhome.parse_search(html)] == [2, 3]


def test_listing_page_gives_the_statement():
    html = page([{"queryKey": ["cardView"], "state": {"data": "1"}},
                 {"queryKey": ["statement"], "state": {"data": {"data": {"statement": {"id": 7, "condition_id": 2}}}}}])
    assert myhome.parse_listing(html)["condition_id"] == 2


def test_a_bot_check_page_is_an_error():
    with pytest.raises(myhome.BlockedError):
        myhome.parse_search("<html>Just a moment...</html>")


@pytest.mark.parametrize("link", [
    "https://www.myhome.ge/en/pr/26921751/3-room-apartment-for-sale-in-vake/",
    "https://www.myhome.ge/en/real-estate/3-room-new-building-apartment-for-sale-in-vake-26921751/",
    "26921751",
])
def test_listing_id_from_any_link(link):
    assert myhome.listing_id(link) == 26921751

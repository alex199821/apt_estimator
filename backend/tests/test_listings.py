"""Each user's analysed flats (listings): filed when a quote is priced, one row per flat, theirs only."""
from fastapi.testclient import TestClient
import pytest

from app import main
from tests.test_api import logged_in, wait

PRICED = {"estimate": 230000.0, "range": [226600.0, 233500.0], "confidence": "high", "neighbourhood": "Saburtalo",
          "area_m2": 120.0, "building": "old", "photo_level": "standard", "failed": None,
          "house_type": {"house_type": "stalin", "sure": "high"},
          "inputs": {"floor": 4, "total_floors": 7, "bedrooms": 3, "condition": "modern",
                     "description_street": "Kostava St", "house_number": "63"}}
LINK = {"url": "https://home.ss.ge/ka/udzravi-qoneba/35499335"}


@pytest.fixture
def api(monkeypatch, tmp_path, store):
    monkeypatch.setenv("BACKEND_SECRET_KEY", "x" * 40)
    monkeypatch.setattr(main, "store", store)
    monkeypatch.setattr(main, "UPLOADS", tmp_path / "uploads")
    return logged_in("me@example.com")


def price_link(api, monkeypatch, estimate=230000.0, url=LINK):
    monkeypatch.setattr(main.quote, "quote_link", lambda u, progress: PRICED | {"estimate": estimate})
    return wait(api, api.post("/quotes/link", json=url).json()["id"])


def test_a_priced_link_is_filed_with_its_facts(api, monkeypatch):
    price_link(api, monkeypatch)
    page = api.get("/listings").json()
    assert page["total"] == 1
    flat = page["items"][0]
    assert flat | {"id": 0, "first_analysed": 0, "last_analysed": 0, "last_quote_id": 0} == {
        "id": 0, "source": "ss", "url": LINK["url"], "neighbourhood": "Saburtalo", "address": "Kostava St 63",
        "area_m2": 120.0, "floor": 4, "floors_total": 7, "building": "old", "rooms": None, "bedrooms": 3,
        "renovation": "modern", "house_type": "stalin", "estimate_usd": 230000.0, "range_low_usd": 226600.0,
        "range_high_usd": 233500.0, "confidence": "high", "photos": None, "description": None,
        "first_analysed": 0, "last_analysed": 0, "last_quote_id": 0}


def test_the_same_flat_twice_is_one_row_with_the_newest_price_and_both_quotes(api, monkeypatch):
    first = price_link(api, monkeypatch, 213000.0)
    second = price_link(api, monkeypatch, 230000.0, {"url": LINK["url"] + "?ref=again"})
    page = api.get("/listings").json()
    assert page["total"] == 1 and page["items"][0]["estimate_usd"] == 230000.0
    flat = api.get(f"/listings/{page['items'][0]['id']}").json()
    assert [q["id"] for q in flat["quotes"]] == [second["id"], first["id"]]
    assert [q["estimate_usd"] for q in flat["quotes"]] == [230000.0, 213000.0]


def test_failed_quotes_file_nothing(api, monkeypatch):
    def refused(url, progress):
        raise main.listing_source.NotPriceable("The ss.ge ad is deleted or inactive.")
    monkeypatch.setattr(main.quote, "quote_link", refused)
    wait(api, api.post("/quotes/link", json=LINK).json()["id"])
    assert api.get("/listings").json()["total"] == 0


def test_an_upload_keeps_its_description_and_photo_count(api, monkeypatch):
    monkeypatch.setattr(main.quote, "quote_upload", lambda text, paths, progress: PRICED)
    text = "Stalin-era 120 m2 flat on Kostava 63, Saburtalo, floor 4 of 7, renovated."
    wait(api, api.post("/quotes/upload", data={"description": text},
                       files=[("photos", ("a.jpg", b"x", "image/jpeg")), ("photos", ("b.jpg", b"y", "image/jpeg"))]
                       ).json()["id"])
    flat = api.get("/listings").json()["items"][0]
    assert flat["source"] == "upload" and flat["description"] == text and flat["photos"] == 2 and flat["url"] is None


def test_others_cannot_see_or_delete_my_flats(api, monkeypatch):
    price_link(api, monkeypatch)
    id = api.get("/listings").json()["items"][0]["id"]
    other = logged_in("other@example.com")
    assert other.get("/listings").json()["total"] == 0
    assert other.get(f"/listings/{id}").status_code == 404
    assert other.delete(f"/listings/{id}").status_code == 404
    assert api.get(f"/listings/{id}").status_code == 200


def test_deleting_a_flat_keeps_its_quotes_in_the_monthly_count(api, monkeypatch):
    price_link(api, monkeypatch)
    id = api.get("/listings").json()["items"][0]["id"]
    assert api.delete(f"/listings/{id}").status_code == 204
    assert api.get("/listings").json()["total"] == 0 and api.get(f"/listings/{id}").status_code == 404
    assert api.get("/quotes/usage").json()["used"] == 1


def test_listings_need_a_login_and_come_in_pages(api, monkeypatch):
    assert TestClient(main.app).get("/listings").status_code == 401
    for n in range(3):
        price_link(api, monkeypatch, url={"url": f"https://www.myhome.ge/en/pr/2676843{n}/"})
    page = api.get("/listings?limit=2").json()
    assert page["total"] == 3 and len(page["items"]) == 2
    assert len(api.get("/listings?limit=2&offset=2").json()["items"]) == 1

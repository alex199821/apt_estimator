"""The quote API with the engine's quote stood in for: no network, no model."""
import time

import pytest
from fastapi.testclient import TestClient

from app import main


def logged_in(email):
    """A client logged in as a new user (every quote call needs a login)."""
    c = TestClient(main.app)
    c.post("/auth/register", json={"email": email, "password": "a-long-password"})
    token = c.post("/auth/login", json={"email": email, "password": "a-long-password"}).json()["access_token"]
    c.headers["Authorization"] = f"Bearer {token}"
    return c


@pytest.fixture
def api(monkeypatch, tmp_path, store):
    monkeypatch.setenv("BACKEND_SECRET_KEY", "x" * 40)
    monkeypatch.setattr(main, "store", store)
    monkeypatch.setattr(main, "UPLOADS", tmp_path / "uploads")
    return logged_in("me@example.com")


def wait(api, id):
    for _ in range(100):
        job = api.get(f"/quotes/{id}").json()
        if job["status"] in ("done", "failed"):
            return job
        time.sleep(0.02)
    raise AssertionError("the job never ended")


def test_a_link_becomes_a_job_that_ends_with_the_quote(api, monkeypatch):
    def fake(url, progress):
        progress("reading"); progress("pricing"); progress("done")
        return {"estimate": 150000, "range": [140000, 160000], "failed": None}
    monkeypatch.setattr(main.quote, "quote_link", fake)
    r = api.post("/quotes/link", json={"url": "https://home.ss.ge/ka/udzravi-qoneba/x-35499335"})
    assert r.status_code == 202
    job = wait(api, r.json()["id"])
    assert job["status"] == "done" and job["result"]["estimate"] == 150000 and job["kind"] == "link"


def test_other_sites_are_refused_before_any_job(api):
    r = api.post("/quotes/link", json={"url": "https://example.com/flat/35499335"})
    assert r.status_code == 422


def test_an_engine_refusal_is_a_failed_job_with_its_message(api, monkeypatch):
    def fake(url, progress):
        raise main.listing_source.NotPriceable("The ss.ge ad is deleted or inactive.")
    monkeypatch.setattr(main.quote, "quote_link", fake)
    job = wait(api, api.post("/quotes/link", json={"url": "https://home.ss.ge/ka/udzravi-qoneba/35499335"}).json()["id"])
    assert job["status"] == "failed" and "deleted" in job["error"]


def test_an_upload_saves_its_photos_and_says_what_is_missing(api, monkeypatch):
    got = {}

    def fake(text, paths, progress):
        got.update(text=text, paths=paths)
        return {"missing": ["floor"], "estimate": None, "failed": "The description does not state: floor"}
    monkeypatch.setattr(main.quote, "quote_upload", fake)
    r = api.post("/quotes/upload", data={"description": "Old 70 m2 flat in Saburtalo, 9-storey building, renovated."},
                 files=[("photos", ("a.jpg", b"jpg-bytes", "image/jpeg")), ("photos", ("b.png", b"png", "image/png"))])
    assert r.status_code == 202
    job = wait(api, r.json()["id"])
    assert job["status"] == "failed" and "floor" in job["error"]
    assert len(got["paths"]) == 2 and got["paths"][0].endswith("01.jpg")


def test_an_upload_needs_a_real_description_and_image_files(api):
    assert api.post("/quotes/upload", data={"description": "flat"},
                    files=[("photos", ("a.jpg", b"x", "image/jpeg"))]).status_code == 422
    assert api.post("/quotes/upload", data={"description": "Old 70 m2 flat in Saburtalo, floor 4 of 9, renovated."},
                    files=[("photos", ("a.pdf", b"x", "application/pdf"))]).status_code == 422


def test_the_log_shows_repeated_links(api, monkeypatch):
    monkeypatch.setattr(main.quote, "quote_link", lambda url, progress: {"estimate": 1, "failed": None})
    for url in ("https://www.myhome.ge/en/pr/26768439/", "https://www.myhome.ge/en/pr/26768439/?ref=x",
                "https://home.ss.ge/ka/udzravi-qoneba/35499335"):
        wait(api, api.post("/quotes/link", json={"url": url}).json()["id"])
    assert [r[:2] for r in main.store.repeats()] == [("myhome:26768439", 2)]


def test_unknown_quote(api):
    assert api.get("/quotes/nope").status_code == 404


def test_every_quote_call_needs_a_login(api):
    anon = TestClient(main.app)
    assert anon.post("/quotes/link", json={"url": "https://home.ss.ge/ka/udzravi-qoneba/35499335"}).status_code == 401
    assert anon.post("/quotes/upload", data={"description": "Old 70 m2 flat in Saburtalo, floor 4 of 9, renovated."},
                     files=[("photos", ("a.jpg", b"x", "image/jpeg"))]).status_code == 401
    assert anon.get("/quotes/anything").status_code == 401


def test_a_quote_is_logged_with_its_user_and_shown_only_to_them(api, monkeypatch):
    monkeypatch.setattr(main.quote, "quote_link", lambda url, progress: {"estimate": 1, "failed": None})
    id = api.post("/quotes/link", json={"url": "https://www.myhome.ge/en/pr/26768439/"}).json()["id"]
    wait(api, id)
    assert main.store.get(id)["user_id"] == main.store.user_by_email("me@example.com")["id"]
    other = logged_in("other@example.com")
    assert other.get(f"/quotes/{id}").status_code == 404


def test_ten_quotes_a_calendar_month_then_429(api, monkeypatch):
    monkeypatch.setattr(main.quote, "quote_link", lambda url, progress: {"estimate": 1, "failed": None})
    lefts = []
    for n in range(10):
        r = api.post("/quotes/link", json={"url": f"https://www.myhome.ge/en/pr/2676843{n}/"})
        assert r.status_code == 202
        lefts.append(r.json()["quotes_left"])
        wait(api, r.json()["id"])
    assert lefts == list(range(9, -1, -1))
    r = api.post("/quotes/link", json={"url": "https://www.myhome.ge/en/pr/26768499/"})
    assert r.status_code == 429 and "used your 10 quotes this month" in r.json()["detail"]
    assert api.get("/quotes/usage").json() | {"resets": None} == {
        "limit": 10, "used": 10, "quotes_left": 0, "running": 0, "running_limit": 2, "resets": None}


def test_failed_quotes_give_their_place_back(api, monkeypatch):
    def refused(url, progress):
        raise main.listing_source.NotPriceable("The ss.ge ad is deleted or inactive.")
    monkeypatch.setattr(main.quote, "quote_link", refused)
    for _ in range(3):
        wait(api, api.post("/quotes/link", json={"url": "https://home.ss.ge/ka/udzravi-qoneba/35499335"}).json()["id"])
    assert api.get("/quotes/usage").json()["quotes_left"] == 10


def test_two_at_a_time(api, monkeypatch):
    import threading
    go = threading.Event()

    def slow(url, progress):
        go.wait(5)
        return {"estimate": 1, "failed": None}
    monkeypatch.setattr(main.quote, "quote_link", slow)
    url = {"url": "https://www.myhome.ge/en/pr/26768439/"}
    ids = [api.post("/quotes/link", json=url).json()["id"] for _ in range(2)]
    third = api.post("/quotes/link", json=url)
    assert third.status_code == 429 and "2 quotes being priced" in third.json()["detail"]
    go.set()
    for id in ids:
        wait(api, id)
    assert api.post("/quotes/link", json=url).status_code == 202


def test_last_months_quotes_do_not_count(store):
    from datetime import datetime, timezone
    from app.db import quotes
    me = store.add_user("me@example.com", "hash")["id"]
    with store.engine.begin() as c:
        c.execute(quotes.insert(), [
            {"id": "a", "user_id": me, "kind": "link", "status": "done", "created": datetime(2026, 11, 30, 23, 59, 59, tzinfo=timezone.utc)},
            {"id": "b", "user_id": me, "kind": "link", "status": "done", "created": datetime(2026, 12, 1, tzinfo=timezone.utc)}])
    got = store.usage(me, at=datetime(2026, 12, 17, tzinfo=timezone.utc))
    assert got == {"used": 1, "running": 0, "resets": "2027-01-01"}

def test_an_upload_over_the_limit_saves_no_photos(api, monkeypatch, tmp_path):
    monkeypatch.setattr(main.store, "reserve", lambda *a, **k: ("month", {"used": 10, "running": 0, "resets": "2027-01-01"}))
    r = api.post("/quotes/upload", data={"description": "Old 70 m2 flat in Saburtalo, floor 4 of 9, renovated."},
                 files=[("photos", ("a.jpg", b"x", "image/jpeg"))])
    assert r.status_code == 429 and "1 January" in r.json()["detail"]
    assert not (tmp_path / "uploads").exists()

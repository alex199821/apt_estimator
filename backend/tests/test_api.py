"""The quote API with the engine's quote stood in for: no network, no model."""
import time

import pytest
from fastapi.testclient import TestClient

from app import main
from app.store import Store


@pytest.fixture
def api(monkeypatch, tmp_path):
    monkeypatch.setattr(main, "store", Store(tmp_path / "q.sqlite"))
    monkeypatch.setattr(main, "UPLOADS", tmp_path / "uploads")
    return TestClient(main.app)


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

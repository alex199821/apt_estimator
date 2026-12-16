"""POST /quotes/check: what an upload lacks, before pricing; and the same advice in a priced upload."""
from fastapi.testclient import TestClient
import pytest

from app import main
from apartment_estimator import upload_check
from tests.conftest import ADVICE
from tests.test_api import logged_in, wait

FORM = {"description": "Old 120 m2 flat on Kostava 63, Saburtalo, floor 4 of 7, renovated."}
PHOTO = [("photos", ("a.jpg", b"jpg-bytes", "image/jpeg"))]


@pytest.fixture
def api(monkeypatch, tmp_path, store):
    monkeypatch.setenv("BACKEND_SECRET_KEY", "x" * 40)
    monkeypatch.setattr(main, "store", store)
    monkeypatch.setattr(main, "UPLOADS", tmp_path / "uploads")
    return logged_in("me@example.com")


def test_a_check_says_what_is_missing_and_prices_nothing(api):
    r = api.post("/quotes/check", data=FORM, files=PHOTO)
    assert r.status_code == 200
    assert r.json()["missing_recommended"] == ADVICE["missing_recommended"] and r.json()["checks_left"] == 29
    assert api.get("/quotes/usage").json()["used"] == 0 and api.get("/listings").json()["total"] == 0


def test_checks_stop_at_30_a_month(api, monkeypatch):
    monkeypatch.setattr(main, "MONTHLY_CHECKS", 2)
    assert [api.post("/quotes/check", data=FORM, files=PHOTO).status_code for _ in range(3)] == [200, 200, 429]


def test_a_failed_check_does_not_count(api, monkeypatch):
    def broken(text, paths, model=None):
        raise TimeoutError("slow")
    monkeypatch.setattr(upload_check, "check", broken)
    assert api.post("/quotes/check", data=FORM, files=PHOTO).status_code == 503
    assert main.store.checks_this_month(main.store.user_by_email("me@example.com")["id"]) == 0


def test_a_check_needs_a_login_and_usable_photos(api):
    assert TestClient(main.app).post("/quotes/check", data=FORM, files=PHOTO).status_code == 401
    assert api.post("/quotes/check", data=FORM, files=[("photos", ("a.pdf", b"x", "application/pdf"))]).status_code == 422


def test_a_priced_upload_carries_the_advice(api, monkeypatch):
    monkeypatch.setattr(main.quote, "quote_upload", lambda text, paths, progress: {"estimate": 1, "failed": None})
    job = wait(api, api.post("/quotes/upload", data=FORM, files=PHOTO).json()["id"])
    assert job["result"]["missing_recommended"] == ADVICE["missing_recommended"]


def test_the_quote_stands_when_the_advice_fails(api, monkeypatch):
    monkeypatch.setattr(main.quote, "quote_upload", lambda text, paths, progress: {"estimate": 1, "failed": None})
    monkeypatch.setattr(upload_check, "check", lambda *a, **k: 1 / 0)
    job = wait(api, api.post("/quotes/upload", data=FORM, files=PHOTO).json()["id"])
    assert job["status"] == "done" and job["result"]["missing_recommended"] is None

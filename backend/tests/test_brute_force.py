"""Brute-force limits on login and register (auth.py): 429 with Retry-After, the password not even checked."""
from datetime import timedelta

import pytest
from fastapi.testclient import TestClient

from app import auth, main
from app.db import auth_attempts
from app.store import now

ME = {"email": "me@example.com", "password": "a-long-password"}


@pytest.fixture
def api(monkeypatch, store):
    monkeypatch.setenv("BACKEND_SECRET_KEY", "x" * 40)
    monkeypatch.setattr(main, "store", store)
    c = TestClient(main.app)
    assert c.post("/auth/register", json=ME).status_code == 201
    return c


def wrong(api, email="me@example.com"):
    return api.post("/auth/login", json={"email": email, "password": "wrong-password"})


def test_five_wrong_passwords_lock_the_email_even_for_the_right_one(api):
    assert [wrong(api).status_code for _ in range(5)] == [401] * 5
    r = api.post("/auth/login", json=ME)
    assert r.status_code == 429 and "Too many wrong passwords for this email" in r.json()["detail"]
    assert 0 < int(r.headers["Retry-After"]) <= 15 * 60


def test_the_lock_tells_nothing_about_whether_an_email_exists(api):
    for email in ("me@example.com", "nobody@example.com"):
        for _ in range(5):
            wrong(api, email)
    real, unknown = wrong(api), wrong(api, "nobody@example.com")
    assert real.status_code == unknown.status_code == 429 and real.json() == unknown.json()

def test_other_emails_still_log_in(api):
    for _ in range(5):
        wrong(api, "someone-else@example.com")
    assert api.post("/auth/login", json=ME).status_code == 200


def test_a_right_password_starts_the_count_again(api):
    for _ in range(4):
        wrong(api)
    assert api.post("/auth/login", json=ME).status_code == 200
    assert [wrong(api).status_code for _ in range(5)] == [401] * 5


def test_the_lock_ends_after_15_minutes(api):
    for _ in range(5):
        wrong(api)
    with main.store.engine.begin() as c:
        c.execute(auth_attempts.update().values(created=now() - timedelta(minutes=16)))
    assert api.post("/auth/login", json=ME).status_code == 200


def test_many_emails_from_one_address_are_stopped(api, monkeypatch):
    monkeypatch.setattr(auth, "LOGIN_FAILS_PER_IP", 6)
    for n in range(6):
        assert wrong(api, f"guess{n}@example.com").status_code == 401
    r = wrong(api, "fresh@example.com")
    assert r.status_code == 429 and "from your connection" in r.json()["detail"]


def test_two_registrations_an_hour_from_one_address(api):
    codes = [api.post("/auth/register", json={"email": f"u{n}@example.com", "password": "a-long-password"}).status_code
             for n in range(2)]
    assert codes == [201, 429]  # the fixture's registration was the first
    r = api.post("/auth/register", json=ME)
    assert "Too many registrations" in r.json()["detail"] and 0 < int(r.headers["Retry-After"]) <= 3600

def test_the_proxy_header_counts_only_when_trusted(api, monkeypatch):
    for n in range(1):
        api.post("/auth/register", json={"email": f"u{n}@example.com", "password": "a-long-password"},
                 headers={"X-Forwarded-For": f"10.0.0.{n}"})
    assert api.post("/auth/register", json={"email": "x@example.com", "password": "a-long-password"},
                    headers={"X-Forwarded-For": "10.0.0.99"}).status_code == 429  # not trusted: one address
    monkeypatch.setattr(auth, "TRUST_PROXY", True)
    assert api.post("/auth/register", json={"email": "y@example.com", "password": "a-long-password"},
                    headers={"X-Forwarded-For": "10.0.0.99"}).status_code == 201

"""Register, log in and who-am-I (auth.py), on a fresh database."""
import pytest
from fastapi.testclient import TestClient

from app import main


@pytest.fixture
def api(monkeypatch, store):
    monkeypatch.setenv("BACKEND_SECRET_KEY", "x" * 40)
    monkeypatch.setattr(main, "store", store)
    return TestClient(main.app)


ME = {"email": "Someone@Example.com", "password": "a-long-password"}


def login(api, **over):
    return api.post("/auth/login", json=ME | over)


def test_register_then_log_in_then_who_am_i(api):
    r = api.post("/auth/register", json=ME)
    assert r.status_code == 201 and r.json()["email"] == "someone@example.com" and "password" not in str(r.json())
    token = login(api).json()["access_token"]
    me = api.get("/auth/me", headers={"Authorization": f"Bearer {token}"}).json()
    assert me["email"] == "someone@example.com" and me["last_login"]


def test_the_password_is_stored_only_as_an_argon2_hash(api):
    api.post("/auth/register", json=ME)
    row = main.store.user_by_email("someone@example.com")
    assert row["password_hash"].startswith("$argon2id$") and ME["password"] not in row["password_hash"]


def test_an_email_registers_once_whatever_its_case(api):
    assert api.post("/auth/register", json=ME).status_code == 201
    assert api.post("/auth/register", json=ME | {"email": "SOMEONE@example.com"}).status_code == 409


def test_bad_registrations_are_refused(api):
    assert api.post("/auth/register", json={"email": "not-an-email", "password": "a-long-password"}).status_code == 422
    assert api.post("/auth/register", json={"email": "a@b.ge", "password": "short"}).status_code == 422


def test_wrong_password_or_unknown_email_get_the_same_answer(api):
    api.post("/auth/register", json=ME)
    a, b = login(api, password="wrong-password"), login(api, email="nobody@example.com")
    assert a.status_code == b.status_code == 401 and a.json() == b.json()


def test_me_needs_a_valid_token(api):
    assert api.get("/auth/me").status_code == 401
    assert api.get("/auth/me", headers={"Authorization": "Bearer nonsense"}).status_code == 401


def test_a_token_signed_with_another_key_is_refused(api, monkeypatch):
    api.post("/auth/register", json=ME)
    token = login(api).json()["access_token"]
    monkeypatch.setenv("BACKEND_SECRET_KEY", "y" * 40)
    assert api.get("/auth/me", headers={"Authorization": f"Bearer {token}"}).status_code == 401

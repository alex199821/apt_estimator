"""The quote's two ways in: a listing link, an upload of photos and a description (listing_source.py, quote.py).
No network, no model: the site reads and the pipeline are stood in for."""
import pytest

from apartment_estimator import listing_source as S, quote


def test_prices_contacts_and_valuations_never_reach_the_pipeline():
    text = ("3-room flat in Saburtalo, 80 m2, floor 5/9.\nPrice 120,000$, bank valuation 125 000.\n"
            "Call 599 12 34 56. Renovated, new windows.")
    out = S.blind_text(text)
    assert "80 m2" in out and "Renovated" in out
    for gone in ("120", "125", "599", "Price", "valuation", "Call"):
        assert gone not in out


MYHOME = {"id": 26768439, "created_at": "2026-12-01 10:00:00", "city_name": "Tbilisi", "district_name": "Vake-Saburtalo",
          "urban_name": "Saburtalo", "address": "Politkovskaya St 5", "street_id": 2008, "area": 70, "floor": 4,
          "total_floors": 9, "comment": "Renovated flat. Price 99,000$.", "images": [{"large": "https://x/1.webp"}],
          "page": {"rooms": 3, "bedrooms": 2, "parameters": {"Status": "Old building"}, "amenities": ["Fridge"]}}


def test_a_myhome_listing_becomes_the_tests_facts():
    e = S.entry_myhome(MYHOME, "https://www.myhome.ge/en/pr/26768439/")
    b = S.to_blind(e, "q_myhome_26768439")
    assert b["apartment"]["building"] == "old" and b["apartment"]["rooms"] == 3
    assert b["location"]["street_id"] == 2008 and b["photos"] == ["https://x/1.webp"]
    assert "99" not in (b["description"]["en"] or "") and "price" not in str(b).lower()


def test_link_quote_reads_then_prices(monkeypatch):
    monkeypatch.setattr(S, "read_myhome", lambda n, client=None: dict(MYHOME))
    monkeypatch.setattr(S, "save_photos", lambda key, urls: len(urls))
    seen = {}

    def run_one(blind, answer, model):
        seen.update(blind=blind, answer=answer)
        return {"key": blind["key"], "estimate": 150000, "range": [140000, 160000], "failed": None, "bank_usd": 1}
    monkeypatch.setattr(quote.pipeline, "run_one", run_one)
    monkeypatch.setattr(quote, "get_model", lambda **k: None)
    steps = []
    got = quote.quote_link("https://www.myhome.ge/en/pr/26768439/", steps.append)
    assert got["estimate"] == 150000 and "bank_usd" not in got
    assert seen["answer"]["id"] == 26768439 and seen["answer"]["bank"] is None
    assert steps == ["reading", "pricing", "done"]


def test_other_sites_are_refused():
    with pytest.raises(S.NotPriceable):
        S.from_link("https://example.com/flat/123456")


def test_an_upload_without_the_floor_is_not_priced(monkeypatch, tmp_path):
    from apartment_estimator import listing_facts
    monkeypatch.setattr(S, "PHOTOS", tmp_path / "photos")
    monkeypatch.setattr(listing_facts, "read", lambda rows, model=None: {
        rows[0][0]: {"neighbourhood": "saburtalo", "area": 70, "floor": None, "total_floors": 9, "building": "old"}})
    monkeypatch.setattr(S, "district_of", lambda u: "Vake-Saburtalo")
    photo = tmp_path / "a.jpg"
    photo.write_bytes(b"x")
    got = quote.quote_upload("Old 70 m2 flat in Saburtalo, 9-storey building. Price 90,000$", [photo])
    assert got["estimate"] is None and got["missing"] == ["floor"]


def test_two_uploads_never_share_saved_readings(monkeypatch, tmp_path):
    from apartment_estimator import listing_facts
    monkeypatch.setattr(S, "PHOTOS", tmp_path / "photos")
    facts = {"neighbourhood": "vake", "area": 60, "floor": 3, "total_floors": 5, "building": "old"}
    monkeypatch.setattr(listing_facts, "read", lambda rows, model=None: {rows[0][0]: facts})
    monkeypatch.setattr(S, "district_of", lambda u: "Vake-Saburtalo")
    a = S.from_upload("Flat one in Vake, 60 m2, 3/5", [])
    b = S.from_upload("Flat two in Vake, 60 m2, 3/5", [])
    assert a[1]["id"] != b[1]["id"] and a[1]["id"] < 0 and a[0]["key"] != b[0]["key"]
    assert a[2] == ["photos"]


def test_the_pipeline_finds_its_readers_in_scripts():
    """The readers run_one loads from scripts/ import from the engine itself, not only from the blind test (the
    first live quote stopped on a missing description_facts)."""
    import importlib
    from apartment_estimator import pipeline  # noqa: F401  (puts scripts/ on the path)
    for name in ("building_names", "description_facts", "measure_first_floor"):
        assert importlib.import_module(name)

from apartment_estimator import photos
from apartment_estimator.estimate import condition_of


def test_photo_level_beats_the_site_label():
    assert condition_of({"condition_id": 1, "photo_level": "old_livable"}) == "old_livable"
    assert condition_of({"condition_id": 1}) == "new"


def test_thumbnails_only_for_myhome_photos():
    assert photos.thumbnail("https://static-api-statements.tnet.ge/a/b.webp").endswith("b_thumb.webp")
    assert photos.thumbnail("https://static.ss.ge/x.jpg") == "https://static.ss.ge/x.jpg"


def test_comparables_are_checked_once(tmp_path, monkeypatch):
    calls = []

    def fake_assess(urls, model, max_photos, small):
        calls.append(urls)
        return photos.Assessment(level="standard", confidence="high", interior_photos=5, reason="plain",
                                 description="Laminate floors, painted walls, a plain white kitchen.")

    monkeypatch.setattr(photos, "assess_condition", fake_assess)
    cache = photos.LevelCache(tmp_path / "levels.json")
    listing = lambda: {"id": 7, "images": [{"large": "https://static-api-statements.tnet.ge/p.webp"}]}
    first, second = [listing()], [listing()]
    assert photos.label_comparables(first, None, cache) == 1
    assert photos.label_comparables(second, None, photos.LevelCache(tmp_path / "levels.json")) == 0
    assert first[0]["photo_level"] == second[0]["photo_level"] == "standard"
    assert second[0]["photo_description"].startswith("Laminate floors")
    assert len(calls) == 1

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


def look(finish, unfinished):
    return photos.Inspection(findings=["laminate floor (1)"], finish=finish, unfinished=unfinished,
                             age_of_renovation="cannot tell", level="modern")


def finish_of(monkeypatch, *looks):
    left = list(looks)

    def fake(urls, model):
        x = left.pop()
        if x is None:
            raise ValueError("unreadable")
        return x

    monkeypatch.setattr(photos, "inspect_finish", fake)
    return photos.subject_finish(["a.jpg"], None)


def test_inspector_needs_two_of_three_looks(monkeypatch):
    bad, good, only_wires, only_plain = look("ordinary", "yes"), look("good", "no"), look("good", "yes"), look("cheap", "no")
    assert finish_of(monkeypatch, bad, bad, good)["basic"]
    assert not finish_of(monkeypatch, bad, good, good)["basic"]
    assert not finish_of(monkeypatch, only_wires, only_plain, bad)["basic"]  # both signs in the same look
    assert finish_of(monkeypatch, bad, bad, None)["basic"]
    assert finish_of(monkeypatch, bad, None, None) is None  # one look is not enough


def test_inspector_only_lowers_modern():
    assert photos.inspected_level("modern", {"basic": True}) == "standard"
    assert photos.inspected_level("modern", {"basic": False}) == photos.inspected_level("modern", None) == "modern"
    assert photos.inspected_level("premium", {"basic": True}) == "premium"
    assert photos.inspected_level("white_frame", {"basic": True}) == "white_frame"


class PlaceModel:
    """Answers one look after another with the given places."""
    def __init__(self, *places):
        self.left = list(places)

    def with_structured_output(self, kind, include_raw):
        return self

    def invoke(self, messages):
        place = self.left.pop()
        if place is None:
            raise ValueError("unreadable")
        return {"raw": None, "parsed": photos.Place(weak_signs=[], strong_signs=[], verdict="right", level="modern",
                                                    place_in_level=place, reason="even walls")}


def test_place_needs_three_of_four_looks(monkeypatch):
    monkeypatch.setattr(photos, "_smaller", lambda url: "data:image/jpeg;base64,AA==")

    def place(*looks, level="modern"):
        found = photos.subject_place(["a.jpg"], level, "new floors", PlaceModel(*looks))
        return found and found["place"]

    strong, weak, middle = "strong end", "weak end", "middle"
    assert place(strong, strong, strong, middle) == strong
    assert place(weak, weak, weak, weak) == weak
    assert place(strong, strong, middle, middle) is None
    assert place(strong, strong, strong, weak) is None  # no look may name the other end
    assert place(strong, strong, strong, None) == strong
    assert photos.subject_place(["a.jpg"], "modern", "", PlaceModel(strong, strong, None, None)) is None
    assert photos.subject_place(["a.jpg"], "white_frame", "", PlaceModel(strong, strong, strong, strong)) is None

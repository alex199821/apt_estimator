import threading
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
    bad, good, nearly_done = look("cheap", "no"), look("good", "no"), look("ordinary", "yes")
    assert finish_of(monkeypatch, bad, bad, good)["basic"]
    assert not finish_of(monkeypatch, bad, good, good)["basic"]
    assert not finish_of(monkeypatch, nearly_done, nearly_done, nearly_done)["basic"]  # nearly finished is finished
    assert finish_of(monkeypatch, bad, bad, None)["basic"]
    assert finish_of(monkeypatch, bad, None, None) is None  # one look is not enough


def test_inspector_only_lowers_modern():
    cheap = {"votes": ["cheap/unfinished", "cheap/complete", "ordinary/complete"]}
    nearly_done = {"basic": True, "votes": ["ordinary/unfinished", "ordinary/unfinished", "cheap/unfinished"]}  # saved by the older rule
    assert photos.inspected_level("modern", cheap) == "standard"
    assert photos.inspected_level("modern", nearly_done) == photos.inspected_level("modern", None) == "modern"
    assert photos.inspected_level("premium", cheap) == "premium"
    assert photos.inspected_level("white_frame", cheap) == "white_frame"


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


class CategoryModel:
    """Answers with the given categories, one per look (None = the call fails)."""
    model = "fake"

    def __init__(self, *looks):
        self.looks, self.lock = list(looks), threading.Lock()

    def with_structured_output(self, schema, include_raw):
        return self

    def invoke(self, messages):
        with self.lock:
            n = self.looks.pop(0)
        if n is None:
            raise RuntimeError("busy")
        return {"raw": None, "parsed": photos.Category(seen=[], looks="plain", made="ordinary", wear="none", category=n,
                                                       reason=f"why {n}")}


def test_a_category_is_the_middle_of_three_looks(monkeypatch):
    monkeypatch.setattr(photos, "_smaller", lambda url: "data:image/jpeg;base64,AA==")

    def of(*looks, level="modern"):
        return photos.subject_category(["a.jpg"], level, CategoryModel(*looks))
    found = of(5, 4, 4)
    assert sorted(found["looks"]) == [4, 4, 5] and found["category"] == 4 and found["reason"] == "why 4"
    assert photos.category_line(found) == "4 of 6, standard (why 4)"
    assert of(5, None, 4)["category"] == 4  # two looks are enough, the lower one counts
    assert of(5, None, None) is None
    assert of(5, 5, 5, level="white_frame") is None  # frames are not graded
    assert photos.subject_category([], "modern", CategoryModel(5, 5, 5)) is None


def _checklist(parts, **more):
    """A Checklist with the five parts in order (floors, walls/ceilings, kitchen, bathroom, doors/windows)."""
    answers = {"structural_damage": "no", "cheap_or_bad_taste": "no", "dated_or_cheap_signs": 0,
               "better_than_ordinary": "no", "design_idea": "no", **more}
    return photos.Checklist(seen=["seen"], **dict(zip(photos.CHECKLIST_PARTS, parts)), **answers)


def test_the_checklist_applies_the_users_rules():
    r, o, d, n = "renovated", "old_but_whole", "decayed", "not_shown"
    cat = lambda parts, **more: photos.checklist_category(_checklist(parts, **more))
    assert cat([o, d, d, o, o]) == 1                      # two parts decayed
    assert cat([o, o, o, r, o]) == 2                      # most parts old, one new bathroom does not change it
    assert cat([o, o, r, r, n]) == 4                      # half old is not most
    assert cat([r, r, r, r, r]) == 4
    assert cat([r, r, r, r, r], cheap_or_bad_taste="yes") == 3
    assert cat([r, r, r, r, r], better_than_ordinary="yes", dated_or_cheap_signs=1) == 5
    assert cat([r, r, r, r, r], better_than_ordinary="yes", dated_or_cheap_signs=2) == 4
    assert cat([r, r, r, r, r], better_than_ordinary="yes", design_idea="yes") == 6
    assert cat([r, r, r, r, r], structural_damage="yes") == 0


def test_the_checklist_decides_only_renovated_or_not():
    today = lambda c: {"looks": [c] * 3, "category": c, "reason": "today"}
    check = lambda c: {"looks": [c] * 3, "category": c, "reason": "checklist"}
    assert photos.mix_categories(today(4), check(2))["category"] == 2   # an old flat the grader called renovated
    assert photos.mix_categories(today(2), check(1))["category"] == 1
    assert photos.mix_categories(today(2), check(4))["category"] == 4   # the checklist says renovated: its grade
    assert photos.mix_categories(today(5), check(4)) == today(5)          # both renovated: today's grade
    assert photos.mix_categories(today(4), None) == today(4)
    assert photos.mix_categories(None, check(4)) is None
    assert photos.mix_categories(None, check(2))["category"] == 2


class BothModel:
    """Today's grader answers `today`, the checklist answers `checklists` (one per look)."""
    model = "fake"

    def __init__(self, today, checklists):
        self.today, self.checklists, self.lock = list(today), list(checklists), threading.Lock()

    def with_structured_output(self, schema, include_raw):
        model = self

        class Bound:
            def invoke(self, messages):
                with model.lock:
                    if schema is photos.Checklist:
                        return {"raw": None, "parsed": model.checklists.pop(0)}
                    n = model.today.pop(0)
                return {"raw": None, "parsed": photos.Category(seen=[], looks="plain", made="ordinary", wear="none",
                                                               category=n, reason=f"why {n}")}
        return Bound()


def test_subject_category_mixes_both_graders(monkeypatch):
    monkeypatch.setattr(photos, "_smaller", lambda url: "data:image/jpeg;base64,AA==")
    r, o, d = "renovated", "old_but_whole", "decayed"
    old = [_checklist([o, o, o, o, o])] * 3
    found = photos.subject_category(["a.jpg"], "old_livable", BothModel([4, 4, 3], old))
    assert found["category"] == 2 and found["checklist"] and "floors old but whole" in found["reason"]
    new = [_checklist([r, r, r, r, r])] * 3
    assert photos.subject_category(["a.jpg"], "modern", BothModel([5, 5, 4], new))["category"] == 5
    monkeypatch.setattr(photos, "USE_CHECKLIST", False)
    assert photos.subject_category(["a.jpg"], "old_livable", BothModel([4, 4, 3], old))["category"] == 4


def test_the_photo_readers_are_told_about_renders():
    # new_104 (16 Dec 2026): its text says "საილუსტრაციო რენდერები" and the grader graded the renders
    assert photos.render_note("საილუსტრაციო რენდერები დაგეხმარებათ უკეთ დაინახოთ")
    assert photos.render_note("Illustrative renders will help you see it") and not photos.render_note("ახალი რემონტით")
    assert photos.RENDERS in photos.PROMPT and photos.RENDERS in photos.CATEGORY_PROMPT
    assert photos._with_note("P", "") == "P" and photos._with_note("P", "N") == "P\n\nN"


def test_in_progress_needs_several_unfinished_rooms():
    # new_128 (16 Dec 2026): one bare ceiling over a finished living-kitchen was called in progress
    assert "several rooms" in photos.LEVELS["in_progress"]
    assert "one unfinished ceiling or bulkhead" in photos.PROMPT

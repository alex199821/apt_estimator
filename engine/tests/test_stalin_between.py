"""The user's rule (17 Dec 2026): a Stalin-era flat is priced halfway between old and new buildings
(tools.STALIN_BETWEEN). No search, no model: both stood in for."""
from apartment_estimator import estimate as E, pipeline, tools


def flat():
    return E.Subject(area=120, floor=4, total_floors=7, building="old", condition="new", urban_id=47)


def test_halfway_in_logs_between_the_old_and_the_new_building_price(monkeypatch):
    monkeypatch.setattr(tools, "search_for", lambda urban_id, area, status: ([{"status": status}], "test"))
    seen = {}

    def priced_as_new(listings, subject):
        seen.update(building=subject.building, status=listings[0]["status"])
        return {"ok": True, "bank_appraisal": 144000, "asking_level_usd_m2": 2000, "comparables_used": 30}
    monkeypatch.setattr(tools, "estimate", priced_as_new)
    got = tools.stalin_between(flat(), {"bank_appraisal": 100000})
    assert seen == {"building": "new", "status": 2}
    assert got["factor"] == 1.2 and got["old_bank"] == 100000 and got["new_bank"] == 144000


def test_no_new_building_price_means_no_change(monkeypatch):
    monkeypatch.setattr(tools, "search_for", lambda *a: ([], "test"))
    monkeypatch.setattr(tools, "estimate", lambda listings, subject: {"ok": False})
    assert tools.stalin_between(flat(), {"bank_appraisal": 100000}) is None


def blind(building):
    return {"key": "x", "apartment": {"building": building}}


def test_only_old_buildings_the_ai_is_sure_of_count(monkeypatch):
    answers = iter([{"house_type": "stalin", "sure": "high", "reason": "says stalinka"},
                    {"house_type": "stalin", "sure": "low", "reason": "a lean"},
                    {"house_type": "unclear", "sure": "high", "reason": "nothing to go on"}])
    monkeypatch.setattr(pipeline.house_types, "of_subject", lambda key, text: next(answers))
    monkeypatch.setattr(pipeline, "facts_text", lambda b: "")
    assert pipeline.house_type_of(blind("old"), {}) == "stalin"
    assert pipeline.house_type_of(blind("old"), {}) is None
    assert pipeline.house_type_of(blind("old"), {}) is None
    assert pipeline.house_type_of(blind("new"), {}) is None

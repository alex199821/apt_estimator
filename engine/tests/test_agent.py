# The agent with a fake model instead of Gemini and a fake myhome.ge (no cost, no network).
from langchain_core.language_models.fake_chat_models import GenericFakeChatModel
from langchain_core.messages import AIMessage

from apartment_estimator import agent as agent_module
from apartment_estimator import tools


class FakeModel(GenericFakeChatModel):
    seen: list = []

    def bind_tools(self, tools, **kwargs):
        return self

    def _generate(self, messages, *args, **kwargs):
        self.seen.append(messages)
        return super()._generate(messages, *args, **kwargs)


class FakeMyhome:
    def __init__(self, listings):
        self.listings = {s["id"]: s for s in listings}

    def search(self, urban_id, area_from, area_to, pages=5, status_id=None):
        return [dict(s) for s in self.listings.values()]

    def listing(self, link_or_id):
        return self.listings[int(link_or_id)]


def test_the_agent_reads_the_listing_then_estimates(monkeypatch, live):
    monkeypatch.setattr(tools, "client", lambda: FakeMyhome(live["vake"]))
    # The street's level as measured on 10 Dec 2026, fixed so a new crawl does not move this test
    monkeypatch.setattr("apartment_estimator.estimate.street_level", lambda *a, **k: {
        "factor": 0.9756, "level": 0.9517, "raw": 0.9499, "listings": 134})
    args = {"neighbourhood": "38", "area": 111, "floor": 7, "total_floors": 14, "building": "new",
            "condition": "old", "street_id": 22087, "exclude_listing_ids": [26921751]}
    fake = FakeModel(messages=iter([
        AIMessage(content="", tool_calls=[{"name": "read_listing", "args": {"link": "26921751"}, "id": "1"}]),
        AIMessage(content="", tool_calls=[{"name": "estimate_price", "args": args, "id": "2"}]),
        AIMessage(content="done"),
    ]))
    monkeypatch.setattr(agent_module, "get_model", lambda **kwargs: fake)

    result = agent_module.build_agent(remember=False, model_name="fake").invoke(
        {"messages": [{"role": "user", "content": "https://www.myhome.ge/en/pr/26921751/"}]})

    assert [m.type for m in result["messages"]] == ["human", "ai", "tool", "ai", "tool", "ai"]
    assert "listing_id: 26921751" in result["messages"][2].content
    estimate = result["messages"][4]
    # $292,000 before the size correction; $288,000 before street levels (its street asks 5% under Vake, 10 Dec 2026)
    assert "Bank-appraisal level: $281,000" in estimate.content
    assert "street x0.9756 from 134 listings" in estimate.content
    assert estimate.artifact["comparables_used"] > 8  # the full result goes to the code, not the AI

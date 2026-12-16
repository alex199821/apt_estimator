import json
from pathlib import Path

import pytest

DATA = Path(__file__).parent / "data" / "live_2026-12-08.json"
# What the "semi-basement" / "house" flags in the captured data stood for: the listing's own words
REJECT_TEXT = {"semi-basement": "semi-basement", "house, not apartment": "private house"}


@pytest.fixture(scope="session")
def live():
    """Live myhome.ge search results captured on 8 Dec 2026 (compact rows), as myhome listing dicts.
    sab: Nutsubidze plateau 56-104 m2; chu: Chugureti 46-86 m2; vake: Vake new buildings 78-144 m2."""
    raw = json.loads(DATA.read_text(encoding="utf-8"))

    def listings(key):
        out = []
        for row in raw[key]:
            r = dict(zip(raw["fields"], row))
            out.append({"id": r["id"], "area": r["area"], "floor": r["floor"], "total_floors": r["total_floors"],
                        "status_id": r["status_id"], "street_id": r["street_id"],
                        "price": {"2": {"price_total": r["price_usd"], "price_square": r["usd_m2"]}},
                        "price_from": bool(r["price_from"]), "project_id": r["project"] or None,
                        "condition_id": r.get("condition_id"), "comment": REJECT_TEXT.get(r["reject"], "")})
        return out

    return {key: listings(key) for key in ("sab", "chu", "vake")}


@pytest.fixture(autouse=True)
def no_comparable_photo_checks(monkeypatch):
    """Tests never call a photo model or read the real photo cache (data/photo_levels.json)."""
    from apartment_estimator import tools
    monkeypatch.setattr(tools, "CHECK_COMPARABLE_PHOTOS", False)


@pytest.fixture(autouse=True)
def no_local_market_copy(monkeypatch):
    """Tests price from their own fake searches, never from the real local market copy (data/market_full.json.gz)."""
    from apartment_estimator import tools
    monkeypatch.setattr(tools, "LOCAL_SEARCH", False)
    monkeypatch.setattr(tools, "NEARBY", False)

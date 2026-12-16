"""The nearby nudge (nearby.py) and the street map (street_geo.py)."""
from datetime import date
from types import SimpleNamespace

from apartment_estimator import nearby, street_geo


def row(i, street, floors=9, number=None, usd_m2=1000):
    return {"id": i, "urban_id": 47, "street_id": street, "status_id": 1, "area": 60, "floor": 3, "total_floors": floors,
            "condition_id": 1, "usd": usd_m2 * 60, "usd_m2": usd_m2, "address": f"street {number or i}"}


def fake_estimate(level):
    def run(ads, subject):
        return {"ok": True, "neighbourhood_level_usd_m2": level,
                "comparables": [{"id": a["id"], "outlier": False} for a in ads]}
    return run


SUBJECT = SimpleNamespace(urban_id=47, street_id=1, building="old", total_floors=9)
GEO = {"47:1": {"osm": "a", "points": [[41.72, 44.70]]}, "47:2": {"osm": "b", "points": [[41.723, 44.70]]},  # 0.3 km
       "47:3": {"osm": "c", "points": [[41.75, 44.70]]}}                                                      # 3.3 km


def test_own_street_with_enough_ads_moves_a_quarter_of_the_way():
    copy = ("2026-12-16", {"47:1": [row(i, 1) for i in range(60)]})
    got = nearby.nudge(SUBJECT, {"neighbourhood_level_usd_m2": 2000}, fake_estimate(1000), copy=copy, geo=GEO)
    assert got["ring_km"] == 0 and got["ads"] == 60
    assert abs(got["factor"] - 0.5 ** 0.25) < 1e-3


def test_too_few_on_the_street_widens_to_the_next_ring_never_past_2_km():
    copy = ("2026-12-16", {"47:1": [row(i, 1) for i in range(20)], "47:2": [row(100 + i, 2) for i in range(40)],
                           "47:3": [row(200 + i, 3) for i in range(500)]})
    got = nearby.nudge(SUBJECT, {"neighbourhood_level_usd_m2": 1000}, fake_estimate(1000), copy=copy, geo=GEO)
    assert got["ring_km"] == 0.5 and got["ads"] == 60  # street 3 (3.3 km) never counts


def test_one_building_is_not_enough():
    copy = ("2026-12-16", {"47:1": [row(i, 1, number=5) for i in range(80)]})
    got = nearby.nudge(SUBJECT, {"neighbourhood_level_usd_m2": 1000}, fake_estimate(800), copy=copy, geo=GEO)
    assert got["factor"] == 1.0


def test_other_heights_and_types_are_left_out():
    ads = [row(i, 1, floors=3) for i in range(60)] + [dict(row(100 + i, 1), status_id=2) for i in range(60)]
    got = nearby.nudge(SUBJECT, {"neighbourhood_level_usd_m2": 1000}, fake_estimate(800), copy=("2026-12-16", {"47:1": ads}), geo=GEO)
    assert got["factor"] == 1.0


def test_a_stale_copy_is_not_used(tmp_path):
    import gzip, json
    p = tmp_path / "m.json.gz"
    p.write_bytes(gzip.compress(json.dumps({"crawled": "2026-12-01", "listings": []}).encode()))
    assert nearby.local_copy(p, today=date(2026, 12, 16))[1] is None
    assert nearby.local_copy(p, today=date(2026, 12, 3))[1] == {}


OTHERS = ("აბაშიძის", "ბერიძის", "გოგიტიძის", "დოლიძის", "ელიავას", "ვაჩნაძის")  # place the neighbourhood's middle


def test_map_keeps_same_name_streets_apart_and_skips_bridges():
    way = lambda name, lat, lon: {"tags": {"name": name}, "center": {"lat": lat, "lon": lon}}  # noqa: E731
    elements = [way("გიორგი მინდელის ხიდი", 41.786, 44.787),                       # a bridge: never a street
                way("ელიზბარ მინდელის ქუჩა", 41.722, 44.708),
                way("პეტრე ქავთარაძის ქუჩა", 41.721, 44.723), way("ლიზიკო ქავთარაძის ქუჩა", 41.710, 44.777),
                *[way(f"{n} ქუჩა", 41.72, 44.71 + i / 100) for i, n in enumerate(OTHERS)]]
    names = {(47, 1): ["მინდელის ქ."], (47, 2): ["ქავთარაძე პ. ქ."],
             **{(47, 10 + i): [f"{n} ქ."] for i, n in enumerate(OTHERS)}}
    geo = street_geo.build(elements, names)
    assert geo["47:1"]["osm"] == "ელიზბარ მინდელის ქუჩა"
    assert geo["47:2"]["osm"] == "პეტრე ქავთარაძის ქუჩა"


def test_main_search_takes_every_ad_of_the_neighbourhood_and_type():
    copy = ("2026-12-16", {"47:1": [row(i, 1) for i in range(100)], "47:2": [dict(row(200, 2), status_id=2)],
                           "48:1": [dict(row(300, 1), urban_id=48)]})
    got = nearby.search(47, 50, 70, status_id=1, copy=copy)
    assert len(got) == 100 and got[0]["price"]["2"]["price_square"] == 1000
    assert nearby.search(47, 50, 70, copy=("2026-12-01", None)) is None  # too old: the caller goes live


def test_quote_falls_back_to_live_myhome_when_the_copy_is_old(monkeypatch):
    from apartment_estimator import tools
    monkeypatch.setattr(tools, "LOCAL_SEARCH", True)
    monkeypatch.setattr(nearby, "local_copy", lambda *a, **k: ("2026-12-01", None))
    monkeypatch.setattr(tools, "client", lambda: SimpleNamespace(search=lambda *a, **k: ["live ad"]))
    assert tools.search_ads(47, 50, 70, 1) == (["live ad"], "live myhome")

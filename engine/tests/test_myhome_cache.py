from apartment_estimator import myhome


def test_searches_are_reused_within_the_cache_hours(tmp_path, monkeypatch):
    monkeypatch.setattr(myhome, "CACHE_DIR", tmp_path)
    calls = []
    fetch = lambda: calls.append(1) or [{"id": 1, "usd": 100000}]
    monkeypatch.setenv("MYHOME_CACHE_HOURS", "12")
    assert myhome._cached("search", "q", fetch) == myhome._cached("search", "q", fetch) == [{"id": 1, "usd": 100000}]
    assert len(calls) == 1
    monkeypatch.setenv("MYHOME_CACHE_HOURS", "0")  # live quotes: always fresh
    myhome._cached("search", "q", fetch)
    assert len(calls) == 2

"""Every apartment for sale in Tbilisi on myhome.ge, labelled with its condition, for street price levels
(scripts/street_levels.py) and later measurements. The site's search stops at 5 pages (120 listings), so each
neighbourhood x condition search that reaches that is split by building type and then by size until every
slice fits. Listings whose seller gave no condition are not included (the condition filter is what labels them).

    uv run python scripts/crawl_market.py          # about an hour; safe to stop and re-run
    uv run python scripts/crawl_market.py --fresh  # start over (forget the saved parts)
    uv run python scripts/crawl_market.py --rent   # flats for rent (monthly) instead, for the income method:
                                                   # data/rent_full.json.gz, one search per neighbourhood

Each finished neighbourhood x condition search is saved at once in data/crawl_parts/, so a stopped crawl
continues where it was on the next run. At the end all parts are merged into data/market_full.json.gz: one row
per listing (reposts are kept; merge them where it matters).
"""
import argparse
from concurrent.futures import ThreadPoolExecutor
from datetime import date
import gzip
import json
from pathlib import Path
import re
import sys
import threading
import time

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from apartment_estimator import myhome  # noqa: E402
from apartment_estimator.myhome import CONDITIONS, URBAN_IDS  # noqa: E402

OUT = Path(__file__).resolve().parents[1] / "data" / "market_full.json.gz"
PARTS = OUT.parent / "crawl_parts"  # one file per finished neighbourhood x condition search
PAGES = 5            # the site's cap
BASE = {"deal_types": 1, "real_estate_types": 1, "cities": 1, "currency_id": 2}
CONDITIONS_ALL = sorted(set(CONDITIONS) | {8})  # 8 = White Plus, not used by the estimator's search yet
KEEP = ["id", "urban_id", "urban_name", "district_name", "street_id", "address", "area", "floor", "total_floors",
        "status_id", "room", "bedroom", "project_id", "last_updated", "price_from"]
client = myhome.Client()
failed, lock, done = [], threading.Lock(), [0]


def plain(text):
    return re.sub(r"\s+", " ", re.sub(r"<[^>]+>|&\w+;", " ", text or "")).strip()


def pages(params):
    """(listings of one search up to the cap, whether the cap was reached, whether every page was read)."""
    found, seen = [], set()
    for page in range(1, PAGES + 1):
        try:
            rows = myhome.parse_search(client.get("/en/real-estate/", {**BASE, **params, "page": page}))
        except Exception as e:
            with lock:
                failed.append((params, f"{type(e).__name__}: {e}"))
            return found, False, False
        new = [s for s in rows if s["id"] not in seen]
        seen.update(s["id"] for s in new)
        found += new
        if len(rows) < 24 or not new:
            return found, False, True
    return found, True, True


def crawl(params, lo=0, hi=None):
    """(listings, every page read) for one slice, split further while it reaches the cap: first by building
    type, then by halving the size range."""
    q = {**params, **({"area_from": lo} if lo else {}), **({"area_to": hi} if hi else {})}
    found, capped, ok = pages(q)
    if not capped:
        return found, ok
    if "statuses" not in params:
        parts = [crawl({**params, "statuses": st}, lo, hi) for st in (1, 2)]
    else:
        top = hi or 400
        if top - lo <= 2:
            return found, ok  # a 2 m² slice still over 120: keep what the cap allows
        mid = round((lo + top) / 2, 1)
        parts = [crawl(params, lo, mid), crawl(params, mid, hi)]
    return [x for rows, _ in parts for x in rows], all(ok for _, ok in parts)


def job(args):
    urban_id, condition_id = args
    part = PARTS / f"{urban_id}_{condition_id}.json"
    if part.exists():
        return json.loads(part.read_text())
    rows, ok = crawl({"urbans": urban_id, "conditions": condition_id})
    out = []
    for s in rows:
        usd = s["price"].get("2") or {}
        out.append({**{k: s.get(k) for k in KEEP}, "condition_id": condition_id, "usd": usd.get("price_total"),
                    "usd_m2": usd.get("price_square"), "text": plain(s.get("comment"))[:600]})
    if ok:  # a search with a failed page is not saved, so the next run tries it again
        PARTS.mkdir(exist_ok=True)
        part.with_suffix(".tmp").write_text(json.dumps(out, ensure_ascii=False))
        part.with_suffix(".tmp").replace(part)
    with lock:
        done[0] += 1
        if done[0] % 50 == 0:
            print(f"{done[0]} of {len(JOBS)} searches", flush=True)
    return out


JOBS = [(u, c) for u in sorted(set(URBAN_IDS.values())) for c in CONDITIONS_ALL]


def rent_job(urban_id):
    """Every flat for rent (monthly) in one neighbourhood, with the condition the seller gave (often none)."""
    part = PARTS / f"{urban_id}.json"
    if part.exists():
        return json.loads(part.read_text())
    rows, ok = crawl({"urbans": urban_id})
    out = []
    for s in rows:
        usd = s["price"].get("2") or {}
        out.append({**{k: s.get(k) for k in KEEP}, "condition_id": s.get("condition_id"), "usd": usd.get("price_total"),
                    "usd_m2": usd.get("price_square"), "text": plain(s.get("comment"))[:600],
                    "title": s.get("dynamic_title")})
    if ok:
        PARTS.mkdir(exist_ok=True)
        part.with_suffix(".tmp").write_text(json.dumps(out, ensure_ascii=False))
        part.with_suffix(".tmp").replace(part)
    with lock:
        done[0] += 1
        if done[0] % 10 == 0:
            print(f"{done[0]} of {len(JOBS)} neighbourhoods", flush=True)
    return out


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--fresh", action="store_true", help="forget the saved parts and crawl everything again")
    p.add_argument("--rent", action="store_true", help="flats for rent (monthly), saved to data/rent_full.json.gz")
    args = p.parse_args()
    if args.rent:
        BASE["deal_types"] = 2
        OUT = OUT.with_name("rent_full.json.gz")
        PARTS = PARTS.with_name("crawl_parts_rent")
        JOBS = sorted(set(URBAN_IDS.values()))
        job = rent_job  # noqa: F811
    if args.fresh:
        for f in PARTS.glob("*.json"):
            f.unlink()
    saved = len(list(PARTS.glob("*.json"))) if PARTS.exists() else 0
    print(f"{saved} of {len(JOBS)} searches already saved; crawling the rest", flush=True)
    started = time.time()
    with ThreadPoolExecutor(3 if args.rent else 6) as pool:
        batches = list(pool.map(job, JOBS))
    merged = {}
    for b in batches:
        for s in b:
            merged.setdefault(s["id"], s)
    OUT.write_bytes(gzip.compress(json.dumps({"crawled": date.today().isoformat(), "listings": list(merged.values())},
                                             ensure_ascii=False).encode()))
    print(f"{len(merged):,} listings from {len(JOBS)} searches in "
          f"{(time.time() - started) / 60:.0f} min; {len(failed)} pages failed (their searches are not saved: "
          f"re-run to retry them) -> {OUT.name}")
    for params, err in failed[:10]:
        print("  failed:", params, err)

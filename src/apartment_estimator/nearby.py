"""The nearby nudge: the neighbourhood stays the base, ads around the flat move it a quarter of the way.

The user (16 Dec 2026): comparables from streets 4 km away make no sense. Pricing from nearby ads ALONE lost on all
three lists (one street is often one developer, one seller, or another kind of building, and the bank values from
the wider market), but as a nudge it helped (blend test, 10 Dec crawl, results in NEXT_STEPS.md; mean miss,
within 5%, within 10%): learning 8.51 / 41 / 69 -> 8.40 / 43 / 69; tuned 7.10 / 51 / 82 -> 7.10 / 53 / 81.

How: the flat's own street, then streets within 0.5, 1, 1.5, 2 km (street_geo, placed by name); in each ring only
ads of the same building type in a building of similar height (FLOOR_BANDS). The first ring with at least MIN_ADS
usable ads (after the estimate's own filters and outlier trimming) from at least MIN_BUILDINGS buildings gives the
nearby middle; the level is then multiplied by (nearby middle / neighbourhood middle) ** WEIGHT, the street factor
kept. No such ring by 2 km, no street, or no fresh local copy: no nudge.

myhome cannot search by street, so the ads come from a local copy of the whole market (scripts/crawl_market.py,
data/market_full.json.gz). A copy older than MAX_AGE_DAYS is not used: a stale copy must not price quietly.
"""
from datetime import date
from functools import lru_cache
import gzip
import json
from pathlib import Path
import re

from apartment_estimator import street_geo

COPY = Path(__file__).resolve().parents[2] / "data" / "market_full.json.gz"
WEIGHT = 0.25
MIN_ADS = 50
MIN_BUILDINGS = 5
RINGS_KM = (0, 0.5, 1.0, 1.5, 2.0)
MAX_AGE_DAYS = 3
FLOOR_BANDS = {"old": ((1, 3), (4, 6), (7, 10), (11, 99)), "new": ((1, 5), (6, 12), (13, 99))}
STATUS = {"old": 1, "new": 2}


def band(building, floors):
    return next((b for b in FLOOR_BANDS.get(building, ()) if floors and b[0] <= floors <= b[1]), None)


def building_key(x):
    """One building: neighbourhood, street and house number, or the number of floors when the ad gives no number."""
    m = re.search(r"(\d+)\s*[ა-ჰa-zA-Z]?\s*$", (x.get("address") or "").strip())
    number = m.group(1) if m and m.group(1) != "0" else f"floors {x.get('total_floors')}"
    return (x.get("urban_id"), x.get("street_id"), number)


def shaped(x):
    """A row of the local copy as a myhome search result."""
    return {"id": x["id"], "status_id": x["status_id"], "area": x["area"], "floor": x["floor"],
            "total_floors": x["total_floors"], "room": x.get("room"), "bedroom": x.get("bedroom"),
            "condition_id": x.get("condition_id"), "street_id": x.get("street_id"), "urban_id": x["urban_id"],
            "address": x.get("address"), "project_id": x.get("project_id"), "price_from": x.get("price_from"),
            "last_updated": x.get("last_updated"), "comment": x.get("text"),
            "price": {"2": {"price_total": x["usd"], "price_square": x["usd_m2"]}}}


@lru_cache(maxsize=2)
def _copy(path, mtime):
    data = json.loads(gzip.decompress(Path(path).read_bytes()))
    by_street = {}
    for x in data["listings"]:
        if x.get("usd") and x.get("area") and x.get("condition_id"):
            by_street.setdefault(f"{x['urban_id']}:{x['street_id']}", []).append(x)
    return data.get("crawled"), by_street


def local_copy(path=None, today=None):
    """(crawled date, {"urban:street_id": [rows]}), or (crawled date, None) when the copy is too old or missing."""
    path = Path(path or COPY)
    if not path.exists():
        return None, None
    crawled, by_street = _copy(str(path), path.stat().st_mtime)
    age = ((today or date.today()) - date.fromisoformat(crawled)).days if crawled else None
    return crawled, by_street if age is not None and age <= MAX_AGE_DAYS else None


def search(urban_id, area_from, area_to, status_id=None, conditions=None, copy=None):
    """The neighbourhood's ads from the local copy, shaped like myhome.Client.search: every ad, no 48-ad cap per
    condition (the user, 16 Dec 2026: "yes", the main search on the local copy too). None when the copy is missing
    or too old: the caller then searches myhome live."""
    crawled, by_street = copy if copy is not None else local_copy()
    if by_street is None:
        return None
    head = f"{urban_id}:"
    return [shaped(x) for k, rows in by_street.items() if k.startswith(head) for x in rows
            if area_from <= x["area"] <= area_to and (not status_id or x["status_id"] == status_id)
            and (conditions is None or x["condition_id"] in conditions)]


def nudge(subject, base, estimate, label=None, copy=None, geo=None):
    """{"factor", "ring_km", "ads", "buildings", "nearby_m2", "neighbourhood_m2", "streets"} for the flat, or a
    {"factor": 1.0, "why": ...} saying why there is none. base: the estimate's result on the neighbourhood's ads.
    estimate: estimate.estimate (passed in, so tests can stand in). label: tools.label_first_floors."""
    none = lambda why: {"factor": 1.0, "why": why}  # noqa: E731
    if not (subject.urban_id and subject.street_id):
        return none("no street")
    fit = band(subject.building, subject.total_floors)
    if not fit or subject.building not in STATUS:
        return none("no floors")
    crawled, by_street = copy if copy is not None else local_copy()
    if by_street is None:
        return none(f"no fresh local market copy (crawled {crawled})")
    key = f"{subject.urban_id}:{subject.street_id}"
    geo = street_geo.table() if geo is None else geo
    for ring in (RINGS_KM if key in geo else (0,)):
        keys = street_geo.near(key, ring, geo)
        ads = [shaped(x) for k in keys for x in by_street.get(k, [])
               if x["status_id"] == STATUS[subject.building] and band(subject.building, x.get("total_floors")) == fit]
        if len(ads) < MIN_ADS:
            continue
        if label:
            label(ads)
        got = estimate(ads, subject)  # its neighbourhood middle: before any street or complex factor
        if not got.get("ok"):
            continue
        used = [c for c in got["comparables"] if not c["outlier"]]
        by_id = {a["id"]: a for a in ads}
        buildings = len({building_key(by_id[c["id"]]) for c in used if c["id"] in by_id})
        if len(used) >= MIN_ADS and buildings >= MIN_BUILDINGS:
            ratio = got["neighbourhood_level_usd_m2"] / base["neighbourhood_level_usd_m2"]
            return {"factor": round(ratio ** WEIGHT, 4), "ring_km": ring, "ads": len(used), "buildings": buildings,
                    "nearby_m2": got["neighbourhood_level_usd_m2"], "neighbourhood_m2": base["neighbourhood_level_usd_m2"],
                    "streets": len(keys), "crawled": crawled}
    return none(f"under {MIN_ADS} ads from {MIN_BUILDINGS} buildings within {RINGS_KM[-1]:g} km")

"""The flat's other listings (the same flat posted by other agents), read for facts and photos, never for prices.

The user (11 Dec 2026): reposts are blocked as comparables because they carry the flat's own asking price, but
they often carry what the main listing leaves out: apt_026's 27 reposts disagree on the floors (10 or 11) and the
balcony area (3, 10 or 20 m2), apt_107's other listing says 2 balconies of 17 m2 where its own says 1 m2, and some
show the building from outside. So each repost's page is read, its price and any figure in its text dropped
(research.clean: no sentence with a number and a money or valuation word, no other number of 10,000+), and only
its facts and photos are kept.

Photos repeat between reposts (agents copy them), so near-identical ones are dropped (a 16x16 average hash on
myhome.ge's thumbnails) before the photos go to the photo checks. The photo checks answer with labels only
(renovation level, building era), so a photo of a price or a valuation could not reach the quote.
"""
from concurrent.futures import ThreadPoolExecutor
import gzip
import io
from pathlib import Path

import httpx

from apartment_estimator import myhome, research

PAGES = Path(__file__).resolve().parents[2] / "data" / "pages"  # listing pages, gzipped, by listing ID
MAX_PAGES = 12      # reposts read per flat (apt_022 has 63; the first dozen carry nearly every fact)
MAX_PHOTOS = 40     # unique photos sent to a photo check, the flat's own first
SAME_PHOTO = 20     # average hashes (256 bits) this close are one photo
# Facts read from a repost's page (never price, total_price or price_*): field -> readable name
FIELDS = {"area": "area_m2", "floor": "floor", "total_floors": "total_floors", "address": "address",
          "street_id": "street_id", "status_id": "status_id", "balconies": "balconies",
          "balcony_area": "balcony_area_m2", "loggia_area": "loggia_area_m2", "porch_area": "porch_area_m2",
          "yard_area": "yard_area_m2", "build_year": "build_year", "height": "ceiling_height",
          "project_type_id": "project_type_id", "material_type": "material", "storeroom_type_id": "storeroom",
          "parking_type": "parking", "heating_type": "heating", "hot_water_type": "hot_water",
          "living_room_type": "living_room", "bathroom_type_id": "bathrooms", "condition": "site_condition"}


def statement(lid, client=None):
    """A listing's page data (cached in data/pages), or None when it is gone or unreadable."""
    path = PAGES / f"{int(lid)}.html.gz"
    try:
        if path.exists():
            return myhome.parse_listing(gzip.decompress(path.read_bytes()).decode())
        html = (client or myhome.Client()).get(f"/en/pr/{int(lid)}/")
        s = myhome.parse_listing(html)
        PAGES.mkdir(exist_ok=True)
        path.write_bytes(gzip.compress(html.encode()))
        return s
    except Exception:
        return None


def facts(s):
    """A repost's facts, without its price: the fields above that it fills, and its text cleaned of figures."""
    out = {name: s.get(f) for f, name in FIELDS.items() if s.get(f) not in (None, 0, "", [])}
    out["id"] = s.get("id")
    text = research.clean((s.get("comment") or "").replace("<br />", " "), 900)
    if text:
        out["text"] = text
    return out


def photo_urls(s):
    return [i.get("large") for i in s.get("images") or [] if isinstance(i, dict) and i.get("large")]


def read(ids, client=None, limit=MAX_PAGES):
    """[(listing id, statement)] for up to `limit` of the IDs, read a few at a time."""
    ids = list(dict.fromkeys(int(i) for i in ids))[:limit]
    client = client or myhome.Client()
    with ThreadPoolExecutor(4) as pool:
        pages = list(pool.map(lambda i: (i, statement(i, client)), ids))
    return [(i, s) for i, s in pages if s]


def _hash(url):
    """A 16x16 average hash of a photo (myhome.ge's thumbnail), or None."""
    from PIL import Image
    try:
        if str(url).startswith(("http://", "https://")):
            from apartment_estimator.photos import thumbnail
            data = httpx.get(thumbnail(url), timeout=20, follow_redirects=True).content
        else:
            data = Path(url).read_bytes()
        im = Image.open(io.BytesIO(data)).convert("L").resize((16, 16))
        px = list(im.getdata())
        mean = sum(px) / len(px)
        return sum(1 << i for i, p in enumerate(px) if p > mean)
    except Exception:
        return None


def unique_photos(own, others, limit=MAX_PHOTOS):
    """The flat's own photos, then the reposts' photos that are not near-copies of one already kept."""
    urls = list(dict.fromkeys(list(own) + list(others)))
    with ThreadPoolExecutor(8) as pool:
        hashes = list(pool.map(_hash, urls))
    kept, seen = [], []
    for u, h in zip(urls, hashes):
        if h is not None and any(bin(h ^ s).count("1") <= SAME_PHOTO for s in seen):
            continue
        kept.append(u)
        if h is not None:
            seen.append(h)
        if len(kept) >= limit:
            break
    return kept


def disagreements(rows):
    """Facts the flat's listings state differently: {name: {value: [listing ids]}} (only those with 2+ values)."""
    out = {}
    for name in ("area_m2", "floor", "total_floors", "street_id", "balconies", "balcony_area_m2", "build_year",
                 "ceiling_height", "status_id"):
        values = {}
        for r in rows:
            if r.get(name) not in (None, ""):
                values.setdefault(str(r[name]), []).append(r["id"])
        if len(values) > 1:
            out[name] = values
    return out

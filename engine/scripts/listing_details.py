"""How fully each test flat's own listing is filled in: the number of detail fields the seller filled on myhome.ge
(balconies, heating, parking, ...), read from its saved page (data/pages/<listing id>.html.gz). These are the flat's
own facts, never its price. On the 11 Dec 2026 runs, 5+ filled fields went with 60% of quotes within 5% of the bank,
0-1 with about 25%.

    uv run python scripts/listing_details.py            # each test flat's count
    uv run python scripts/listing_details.py --min 5    # only the keys with 5+ (comma-separated, for --only)
"""
import argparse
import gzip
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from apartment_estimator import myhome  # noqa: E402

DATA = Path(__file__).resolve().parents[1] / "data"
FIELDS = ["balconies", "balcony_area", "hot_water_type_id", "heating_type_id", "parking_type_id", "door_window_type_id",
          "material_type_id", "storeroom_type_id", "bathroom_type_id", "build_year", "living_room_type", "height",
          "yard_area", "porch_area", "loggia_area", "storeroom_area"]


def filled(statement):
    return [k for k in FIELDS if statement.get(k) not in (None, 0, "", [])]


def per_flat():
    ans = json.loads((DATA / "bank_valuations.json").read_text())["apartments"]
    out = {}
    for a in ans:
        lid = (a.get("url") or "") and myhome.listing_id(a["url"]) if a.get("url") else None
        p = DATA / "pages" / f"{lid}.html.gz"
        if not lid or not p.exists():
            continue
        try:
            s = myhome.parse_listing(gzip.decompress(p.read_bytes()).decode())
        except Exception:
            continue
        out[a["blind_key"]] = filled(s)
    return out


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--min", type=int)
    a = ap.parse_args()
    flats = per_flat()
    if a.min is not None:
        print(",".join(k for k, v in sorted(flats.items()) if len(v) >= a.min))
    else:
        for k, v in sorted(flats.items()):
            print(f"{k}  {len(v):2d}  {', '.join(v)}")

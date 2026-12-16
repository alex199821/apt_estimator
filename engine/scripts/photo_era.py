# The building's era and class from a new-building flat's saved photos (11 Dec 2026). myhome's "new building"
# covers everything from the 1990s to today; several big misses (apt_077, large Saburtalo flats) look like
# 2000s buildings priced from new towers. Cached in data/photo_era_subjects.json.
#     uv run python scripts/photo_era.py
import json, sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from typing import Literal
from pydantic import BaseModel, Field
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from dotenv import load_dotenv; load_dotenv(ROOT / ".env", override=False)
from apartment_estimator import photos
from apartment_estimator.model import get_model

OUT = ROOT / "data/photo_era_subjects.json"


class Era(BaseModel):
    era: Literal["before 2000", "2000-2012", "2013-2019", "2020 or later", "unclear"] = Field(
        description="When the BUILDING was built, judged from the building itself: facade, windows and frames, "
                    "balcony railings, entrance, staircase and lift, gas pipes or meters on the facade, the "
                    "neighbouring buildings seen from the windows. Not from the flat's renovation.")
    building_class: Literal["economy", "comfort", "business", "premium", "unclear"] = Field(
        description="The building's class: economy (plain block, basic shared spaces), comfort (ordinary modern "
                    "building), business (quality facade, lobby, landscaped yard), premium (high-end materials, "
                    "concierge, designed lobby)")
    building_shown: bool = Field(description="Whether any photo shows the building's exterior, entrance or staircase")
    evidence: str = Field(description="One or two sentences: what in the photos shows the era and class")


PROMPT = ("These are the photos of one apartment for sale in Tbilisi, in a building the site calls 'new' (built "
          "after the Soviet era). Judge the BUILDING, not the flat's renovation: when was it built and what class "
          "is it? Use the facade, windows, balconies, entrance, staircase, lift, and the views out of the windows. "
          "Say unclear when the photos do not show enough.")


def check(key):
    files = sorted(str(p) for p in (ROOT / "data/photos" / key).glob("*"))[:16]
    images = [photos._download(f) for f in files]
    content = [{"type": "text", "text": PROMPT}] + [{"type": "image_url", "image_url": {"url": i}} for i in images]
    out = get_model(timeout=120).with_structured_output(Era).invoke([{"role": "user", "content": content}])
    return key, out.model_dump()


if __name__ == "__main__":
    b = json.load(open(ROOT / "data/apartments_blind.json"))["apartments"]
    keys = [a["key"] for a in b if a["apartment"]["building"] == "new" and list((ROOT / "data/photos" / a["key"]).glob("*"))]
    done = json.loads(OUT.read_text()) if OUT.exists() else {}
    todo = [k for k in keys if k not in done]
    print(f"{len(keys)} new-building flats with photos; {len(todo)} to check", flush=True)

    def safe(k):
        try:
            return check(k)
        except Exception as e:
            print(k, "failed:", type(e).__name__, str(e)[:120], flush=True)
            return k, None

    with ThreadPoolExecutor(6) as pool:
        for k, t in pool.map(safe, todo):
            if t:
                done[k] = t
    OUT.write_text(json.dumps(done, ensure_ascii=False, indent=1))
    print(f"saved {len(done)} -> {OUT.name}")

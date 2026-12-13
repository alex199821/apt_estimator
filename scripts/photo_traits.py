# Italian-yard signs and the user's traits (10 Dec 2026) from each old-building test flat's saved photos.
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

class Traits(BaseModel):
    italian_yard: Literal["yes", "no", "unclear"] = Field(description="Is the flat in a traditional Tbilisi 'Italian yard' building: an old building around a shared inner courtyard, usually with wooden or iron galleries/balconies running along the courtyard, external shared stairs, flats opening onto the galleries")
    windows_face: Literal["street", "yard", "both", "greenery or open view", "unclear"] = Field(description="What the flat's main windows look onto, from the window views in the photos")
    yard_state: Literal["run down", "ordinary", "kept or renovated", "not shown"] = Field(description="State of the courtyard / shared spaces / staircase if shown")
    bathroom: Literal["inside the flat", "across a shared hallway, gallery or yard", "unclear"]
    kitchen: Literal["inside the flat", "across a shared hallway, gallery or yard", "unclear"]
    structure: Literal["no damage seen", "cracks", "serious damage", "unclear"] = Field(description="Visible structural damage: cracks in walls or ceilings, sagging, broken walls or floors, temporary supports")
    entrance: Literal["from the street", "through the yard or gallery", "unclear"]
    evidence: str = Field(description="One or two sentences: what in the photos shows the above")

PROMPT = ("These are the photos of one apartment for sale in Tbilisi, in an old building. Look at every photo, "
          "including the views out of the windows, the building, the courtyard and the staircase if shown, and "
          "answer each question from what the photos show. Say unclear or not shown when the photos do not show it.")

def check(key):
    files = sorted(str(p) for p in (ROOT / "data/photos" / key).glob("*"))[:16]
    images = [photos._download(f) for f in files]
    content = [{"type": "text", "text": PROMPT}] + [{"type": "image_url", "image_url": {"url": i}} for i in images]
    out = get_model(timeout=120).with_structured_output(Traits).invoke([{"role": "user", "content": content}])
    return key, out.model_dump()

if __name__ == "__main__":
    b = json.load(open(ROOT / "data/apartments_blind.json"))["apartments"]
    keys = [a["key"] for a in b if a["apartment"]["building"] in ("old", None) and list((ROOT / "data/photos" / a["key"]).glob("*"))]
    out_file = ROOT / "data/photo_traits_subjects.json"
    done = json.loads(out_file.read_text()) if out_file.exists() else {}
    todo = [k for k in keys if k not in done]
    print(f"{len(keys)} old-building flats with photos; {len(todo)} to check", flush=True)
    def safe(k):
        try: return check(k)
        except Exception as e: print(k, "failed:", type(e).__name__, str(e)[:120], flush=True); return k, None
    with ThreadPoolExecutor(6) as pool:
        for k, t in pool.map(safe, todo):
            if t: done[k] = t
    out_file.write_text(json.dumps(done, ensure_ascii=False, indent=1))
    print(f"saved {len(done)} -> {out_file.name}")

# Facts a listing's description states that the site's fields miss (Gemini Flash Lite), cached by listing ID in
# data/description_facts.json:
# - the street the building is on: agents post flats under a dearer street or neighbourhood for search
#   visibility (apt_106: listed on Gelovani, Saburtalo; the text says Vaso Godziashvili St, Vashlijvari ascent);
# - whether the flat itself is an attic (mansard) floor (apt_120: "It is an attic floor");
# - whether it is partly below street level (apt_066: "the first floor is a half-basement").
import hashlib, json, sys, threading
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from pydantic import BaseModel, Field
ROOT = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT / "src"))
from dotenv import load_dotenv; load_dotenv(ROOT / ".env", override=False)
from apartment_estimator.model import LITE_MODEL, get_model
CACHE = ROOT / "data/description_facts.json"
cache = json.loads(CACHE.read_text()) if CACHE.exists() else {}
lock = threading.Lock()


class Facts(BaseModel):
    n: int = Field(description="the listing's number in the list")
    street: str | None = Field(description="The street the apartment's building stands on, exactly as the description states it "
                               "(e.g. 'Vaso Godziashvili Street', 'ჭავჭავაძის გამზირი'). Only a street the text says the flat "
                               "IS on or located at; NOT a street it is near, next to, minutes from, or has a view of. Null if "
                               "the text states none.")
    neighbourhood: str | None = Field(description="The district or neighbourhood the description says the flat is in, if stated")
    attic: bool = Field(description="True only if the apartment itself is an attic or mansard floor (an 'attic-type' "
                        "or 'mansard-type' flat, 'attic floor', sloped ceilings). False if it merely comes with extra "
                        "attic space, has a storage attic, or the attic is only mentioned.")
    half_basement: bool = Field(description="True only if the description SAYS IN WORDS that the apartment itself "
                                "(its living space, or most of it) is partly below street level: 'half-basement', "
                                "'semi-basement', 'ნახევრად სარდაფი', 'полуподвал', or a 'lower first floor'. Never "
                                "infer it from a first floor, an Italian yard, or a basement storeroom (even one "
                                "counted in the flat's area).")


class Batch(BaseModel):
    items: list[Facts]


PROMPT = ("Below are descriptions of apartments for sale in Tbilisi. For each, give the street the building is on "
          "and the neighbourhood, only as the description itself states them (do not guess), and whether the flat "
          "itself is an attic floor or a half-basement.\n\n")


def extract(rows, model):
    """rows: [(listing_id, text)] -> fills the cache."""
    todo = [r for r in rows if str(r[0]) not in cache]
    def one(b):
        body = "\n\n".join(f"[{n}]\n{(t or '')[:1500]}" for n, (_, t) in enumerate(b, 1))
        try:
            out = model.with_structured_output(Batch).invoke(PROMPT + body)
        except Exception as e:
            print("batch failed:", type(e).__name__, str(e)[:100], flush=True); return
        with lock:
            for it in out.items:
                if 1 <= it.n <= len(b):
                    cache[str(b[it.n - 1][0])] = it.model_dump(exclude={"n"})
    with ThreadPoolExecutor(8) as pool:
        list(pool.map(one, [todo[i:i + 20] for i in range(0, len(todo), 20)]))
    CACHE.write_text(json.dumps(cache, ensure_ascii=False))
    return {str(r[0]): cache.get(str(r[0])) for r in rows}


class Layout(BaseModel):
    duplex: bool = Field(description="True only if the apartment itself is a duplex or triplex: two or more levels joined inside")
    whole_floor: bool = Field(description="True only if the text says the apartment takes up the whole floor of its building")
    private_lift: bool = Field(description="True only if the text says the apartment has its own private or individual lift")


LAYOUTS = ROOT / "data/layout_facts.json"  # listing ID -> Layout, apart from CACHE so those answers stay as they are
layouts = json.loads(LAYOUTS.read_text()) if LAYOUTS.exists() else {}


# The layout, area-parts and basement readers run on Flash Lite (the user, 16 Dec 2026: no worse than 3.8 Flash on the
# learning flats).
def layout(listing_id, text, model=None):
    """What the description says of the flat's layout (duplex, whole floor, own lift), read once per listing."""
    if str(listing_id) not in layouts:
        if not (text or "").strip():
            return {}
        model = model or get_model(name=LITE_MODEL, timeout=120)
        out = model.with_structured_output(Layout).invoke(
            "This describes one apartment for sale in Tbilisi. Answer only from what the text says; false when it "
            "does not say.\n\n" + text[:2500]).model_dump()
        with lock:
            layouts[str(listing_id)] = out
            LAYOUTS.write_text(json.dumps(layouts, ensure_ascii=False))
    return layouts[str(listing_id)]


class AreaParts(BaseModel):
    outdoor_m2: float | None = Field(description="m2 of the flat's own terrace, veranda and balconies together, ONLY when "
                                     "the text says they are part of the listed total area (inner + outdoor = total). "
                                     "Null when it gives no number, or does not say they are inside the total")
    extension: bool = Field(description="True only if the text says part of the flat's own living area was added later by "
                            "an extension built onto the building (a capital extension, a built-out loggia). False for a "
                            "storeroom added on top of the listed area")


class BasementPart(BaseModel):
    basement_m2: float | None = Field(description="m2 of the flat's own basement, cellar or storeroom ONLY when the text "
                                      "says it is part of the listed total area (living area + basement = total). Null "
                                      "when it gives no number, when it comes on top of the listed area ('83 m2 + 30 m2 "
                                      "half-basement as a gift', '57.7 m2 + 6 m2 storeroom'), when it is shared with "
                                      "neighbours, or when it is a lived-in level of the flat (a duplex whose lower floor "
                                      "is a half-basement)")


BASEMENTS = ROOT / "data/basement_parts.json"  # listing ID and a hash of the text read -> BasementPart (16 Dec 2026)
basement_cache = json.loads(BASEMENTS.read_text()) if BASEMENTS.exists() else {}


def basement_part(listing_id, area, text, research=None):
    """The basement m2 counted inside the listed area, from its description and the research (own cache, so the
    saved outdoor readings stay as they are)."""
    body = f"{(text or '')[:2500]}\n\nFound in the flat's other listings:\n{(research or '')[:2500]}"
    key = f"{listing_id}:{hashlib.sha1(body.encode()).hexdigest()[:10]}"
    if key not in basement_cache:
        out = get_model(name=LITE_MODEL, timeout=120).with_structured_output(BasementPart).invoke(
            f"This is about one apartment for sale in Tbilisi, listed total area {area} m2. Answer only from what the text "
            "says.\n\n" + body).model_dump()
        with lock:
            basement_cache[key] = out
            BASEMENTS.write_text(json.dumps(basement_cache, ensure_ascii=False))
    return basement_cache[key]


PARTS = ROOT / "data/area_parts.json"  # listing ID and a hash of the text read -> AreaParts
parts_cache = json.loads(PARTS.read_text()) if PARTS.exists() else {}


def area_parts(listing_id, area, text, research=None):
    """What of the listed m2 is outdoors and whether the flat was built out, from its description and the research."""
    body = f"{(text or '')[:2500]}\n\nFound in the flat's other listings:\n{(research or '')[:2500]}"
    key = f"{listing_id}:{hashlib.sha1(body.encode()).hexdigest()[:10]}"
    if key not in parts_cache:
        out = get_model(name=LITE_MODEL, timeout=120).with_structured_output(AreaParts).invoke(
            f"This is about one apartment for sale in Tbilisi, listed total area {area} m2. Answer only from what the text "
            "says.\n\n" + body).model_dump()
        with lock:
            parts_cache[key] = out
            PARTS.write_text(json.dumps(parts_cache, ensure_ascii=False))
    return parts_cache[key]


if __name__ == "__main__":
    A = {a["blind_key"]: a for a in json.load(open(ROOT / "data/bank_valuations.json"))["apartments"]}
    B = json.load(open(ROOT / "data/apartments_blind.json"))["apartments"]
    rows = [(A[b["key"]]["id"], " ".join(str(v or "") for v in b["description"].values())) for b in B]
    got = extract(rows, get_model(name="google_genai:gemini-3.5-flash-lite", timeout=120))
    print(f"test flats: {len(got)}; a street stated in {sum(1 for v in got.values() if v and v.get('street'))}; "
          f"attic flats: {sum(1 for v in got.values() if v and v.get('attic'))}; "
          f"half-basements: {sum(1 for v in got.values() if v and v.get('half_basement'))}")

# What kind of first floor is it, and what is each kind worth? (the user, 11 Dec 2026: a first floor in a Soviet
# block is a minus, one onto a dark Italian yard a big minus, one with its own garden, terrace or yard neutral or
# even a plus). Gemini Flash Lite reads every first-floor listing's text in the crawl; each kind's asking $/m2 is
# compared with the middle floors (not first, not top) of the same neighbourhood, building type, condition and size
# band. The answers are cached by listing ID in data/first_floor_facts.json, so comparables can use them too.
#
#   .venv/bin/python scripts/measure_first_floor.py            # classify what is not cached yet, then analyse
#   .venv/bin/python scripts/measure_first_floor.py --analyse  # analyse the cache only
#   .venv/bin/python scripts/measure_first_floor.py --photos   # judge 300 old + 200 new first floors' photos
import collections, gzip, json, random, statistics as st, sys, threading
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from pydantic import BaseModel, Field
ROOT = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT / "src"))
from dotenv import load_dotenv; load_dotenv(ROOT / ".env", override=False)
from apartment_estimator.estimate import size_band
CACHE = ROOT / "data/first_floor_facts.json"
cache = json.loads(CACHE.read_text()) if CACHE.exists() else {}
lock = threading.Lock()


class FirstFloor(BaseModel):
    n: int = Field(description="the listing's number in the list")
    private_outdoor: bool = Field(description="True only if the apartment has its OWN yard, garden, lawn, terrace or "
                                  "patio that only this flat uses (e.g. 'private yard', 'own garden', 'terrace of "
                                  "30 sq.m.', 'exit to the garden'). False for the building's common or shared yard, "
                                  "an ordinary balcony or loggia, or a yard merely nearby.")
    outdoor_in_area: bool = Field(description="True only if the text says that yard, garden or terrace is counted in "
                                  "the apartment's stated area (e.g. '72 sq.m. = 48 sq.m. apartment + 24 sq.m. yard').")
    italian_yard: bool = Field(description="True if the building is an old Tbilisi Italian-yard (courtyard) house, or "
                               "the flat opens onto such a shared inner courtyard ('Italian yard', 'იტალიური ეზო', "
                               "'итальянский двор').")
    street_entrance: bool = Field(description="True if the flat has its own entrance from the street, or the text says "
                                  "it suits commercial use, an office, a shop or a business.")
    raised: bool = Field(description="True if the text says it is a high or raised first floor (above street level, "
                         "above a basement or parking).")
    half_basement: bool = Field(description="True only if the text SAYS the flat itself is partly below street level: "
                                "'half-basement', 'semi-basement', 'ნახევრად სარდაფი', 'полуподвал', 'lower first floor'.")


class Batch(BaseModel):
    items: list[FirstFloor]


PROMPT = ("Each text below describes a FIRST-FLOOR apartment for sale in Tbilisi. For each, answer only from what the "
          "text says; when it does not say, answer False.\n\n")


def market():
    """Listings after reposts, each with its ratio to the middle floors of its cell."""
    crawl = json.loads(gzip.decompress((ROOT / "data/market_full.json.gz").read_bytes()))["listings"]
    test = {i for a in json.loads((ROOT / "data/bank_valuations.json").read_text())["apartments"]
            for i in [a["id"], *a.get("duplicate_listings", [])]}
    seen, rows = set(), []
    for x in crawl:
        key = (x["urban_id"], x["street_id"], round(x["area"] or 0), x["floor"], x["total_floors"], round(x["usd"] or 0, -3))
        if key in seen or not x.get("usd_m2") or x.get("price_from") or (x.get("floor") or 0) <= 0 or not x.get("total_floors"):
            continue
        seen.add(key)
        if x["id"] not in test:
            rows.append(x)
    cell = lambda x: (x["urban_id"], x["status_id"], x["condition_id"], size_band(x["area"]))
    middle = collections.defaultdict(list)
    for x in rows:
        if 1 < x["floor"] < x["total_floors"]:
            middle[cell(x)].append(x["usd_m2"])
    med = {k: st.median(v) for k, v in middle.items() if len(v) >= 5}
    for x in rows:
        m = med.get(cell(x))
        x["ratio"] = x["usd_m2"] / m if m else None
    return rows


def classify(rows):
    from apartment_estimator.model import get_model
    model = get_model(name="google_genai:gemini-3.5-flash-lite", timeout=120)
    todo = [x for x in rows if str(x["id"]) not in cache and (x.get("text") or "").strip()]
    print(f"{len(todo)} first floors to read", flush=True)
    done = [0]

    def one(b):
        body = "\n\n".join(f"[{n}]\n{(x.get('text') or '')[:1500]}" for n, x in enumerate(b, 1))
        try:
            out = model.with_structured_output(Batch).invoke(PROMPT + body)
        except Exception as e:
            print("batch failed:", type(e).__name__, str(e)[:100], flush=True); return
        with lock:
            for it in out.items:
                if 1 <= it.n <= len(b):
                    cache[str(b[it.n - 1]["id"])] = it.model_dump(exclude={"n"})
            done[0] += 1
            if done[0] % 20 == 0:
                CACHE.write_text(json.dumps(cache, ensure_ascii=False)); print(f"  {done[0] * 20} read", flush=True)
    with ThreadPoolExecutor(8) as pool:
        list(pool.map(one, [todo[i:i + 20] for i in range(0, len(todo), 20)]))
    CACHE.write_text(json.dumps(cache, ensure_ascii=False))


class Outdoor(BaseModel):
    n: int = Field(description="the listing's number in the list")
    house: bool = Field(description="True if this is a private house, cottage, townhouse or villa rather than a flat "
                        "in an apartment building")
    indoor_area: float | None = Field(description="The apartment's own indoor (living) area in m2, if the text states it "
                                      "apart from any yard, garden, terrace or veranda; else null")
    outdoor_area: float | None = Field(description="The area in m2 of the flat's own yard, garden, terrace or veranda, "
                                       "if the text states it; else null")


class OutdoorBatch(BaseModel):
    items: list[Outdoor]


def outdoor_areas(rows):
    """Second pass on first floors with their own outdoor space: indoor and outdoor areas, and houses (cached in
    the same file under "outdoor")."""
    from apartment_estimator.model import get_model
    model = get_model(name="google_genai:gemini-3.5-flash-lite", timeout=120)
    todo = [x for x in rows if (cache.get(str(x["id"])) or {}).get("private_outdoor")
            and "outdoor" not in cache[str(x["id"])]]
    print(f"{len(todo)} first floors with their own outdoor space to measure", flush=True)

    def one(b):
        body = "\n\n".join(f"[{n}] (listed area {x['area']} m2)\n{(x.get('text') or '')[:1500]}" for n, x in enumerate(b, 1))
        try:
            out = model.with_structured_output(OutdoorBatch).invoke(
                "Each text describes a first-floor property for sale in Tbilisi with its own yard, garden or terrace. "
                "Give only the numbers the text states.\n\n" + body)
        except Exception as e:
            print("batch failed:", type(e).__name__, str(e)[:100], flush=True); return
        with lock:
            for it in out.items:
                if 1 <= it.n <= len(b):
                    cache[str(b[it.n - 1]["id"])]["outdoor"] = it.model_dump(exclude={"n"})
    with ThreadPoolExecutor(8) as pool:
        list(pool.map(one, [todo[i:i + 20] for i in range(0, len(todo), 20)]))
    CACHE.write_text(json.dumps(cache, ensure_ascii=False))


def outdoor_ratio(x):
    """(kind, ratio) for a first floor with its own outdoor space: houses apart; when the listed area holds the
    yard (listed area = indoor + outdoor, within 3 m2), the ratio per indoor m2."""
    o = (cache.get(str(x["id"])) or {}).get("outdoor") or {}
    if o.get("house"):
        return "house", x["ratio"]
    i, out = o.get("indoor_area"), o.get("outdoor_area")
    if i and out and abs(i + out - x["area"]) <= 3:
        return "yard counted in area", x["ratio"] * x["area"] / i
    if i and abs(i - x["area"]) <= 3:
        return "yard not counted", x["ratio"]
    return "areas not stated", x["ratio"]


PHOTO_CACHE = ROOT / "data/photo_first_floor_market.json"


def photo_sample(rows, n_old, n_new):
    """The photo check (photos.assess_first_floor) on a random sample of first floors: darkness, Italian yard and
    own garden as the photos show them, which sellers rarely write. Cached by listing ID."""
    from apartment_estimator import myhome, photos
    from apartment_estimator.model import get_model
    done = json.loads(PHOTO_CACHE.read_text()) if PHOTO_CACHE.exists() else {}
    random.seed(11)
    pick = []
    for status, n in ((1, n_old), (2, n_new)):
        pool = [x for x in rows if x["floor"] == 1 and x["status_id"] == status and x["ratio"]]
        pick += random.sample(pool, min(n, len(pool)))
    todo = [x for x in pick if str(x["id"]) not in done]
    print(f"{len(todo)} first floors to judge from photos", flush=True)
    client, model = myhome.Client(), get_model(timeout=120)

    def one(x):
        try:
            statement = client.listing(x["id"])
            urls = [i.get("large") for i in statement.get("images") or [] if isinstance(i, dict) and i.get("large")]
            seen = photos.assess_first_floor([photos.thumbnail(u) for u in urls[:10]], model, max_photos=10)
        except Exception as e:
            print("failed", x["id"], type(e).__name__, str(e)[:80], flush=True); return
        if seen:
            with lock:
                done[str(x["id"])] = seen.model_dump()
                if len(done) % 25 == 0:
                    PHOTO_CACHE.write_text(json.dumps(done, ensure_ascii=False)); print(f"  {len(done)} judged", flush=True)
    with ThreadPoolExecutor(16) as pool:
        list(pool.map(one, todo))
    PHOTO_CACHE.write_text(json.dumps(done, ensure_ascii=False))


def analyse_photos(rows):
    done = json.loads(PHOTO_CACHE.read_text()) if PHOTO_CACHE.exists() else {}
    random.seed(0)

    def show(name, xs):
        if len(xs) < 5:
            print(f"  {name:<34} {len(xs):4} listings: too few"); return
        bs = sorted(st.median(random.choices(xs, k=len(xs))) - 1 for _ in range(2000))
        print(f"  {name:<34} {len(xs):4} listings: {st.median(xs) - 1:+6.1%} vs middle floors  (95%: {bs[50]:+.1%} to {bs[1950]:+.1%})")
    for status, name in [(1, "old buildings"), (2, "new buildings")]:
        f1 = [x for x in rows if x["status_id"] == status and x["floor"] == 1 and x["ratio"] and str(x["id"]) in done]
        print(f"\n{name}, judged from photos")
        show("all judged", [x["ratio"] for x in f1])
        for field in ("light", "italian_yard", "private_outdoor", "windows_face"):
            by = collections.defaultdict(list)
            for x in f1:
                by[done[str(x["id"])][field]].append(x["ratio"])
            for k, v in sorted(by.items(), key=lambda kv: -len(kv[1])):
                show(f"{field}: {k}", v)


def kind(f):
    """One kind per listing, the strongest trait first."""
    if not f:
        return None
    for k in ("half_basement", "italian_yard", "private_outdoor", "street_entrance", "raised"):
        if f.get(k):
            return k + ("_in_area" if k == "private_outdoor" and f.get("outdoor_in_area") else "")
    return "ordinary"


def analyse(rows):
    random.seed(0)

    def show(name, xs):
        if len(xs) < 5:
            print(f"  {name:<28} {len(xs):4} listings: too few"); return
        bs = sorted(st.median(random.choices(xs, k=len(xs))) - 1 for _ in range(2000))
        print(f"  {name:<28} {len(xs):4} listings: {st.median(xs) - 1:+6.1%} vs middle floors  (95%: {bs[50]:+.1%} to {bs[1950]:+.1%})")
    for status, name in [(1, "old buildings"), (2, "new buildings")]:
        print(f"\n{name}")
        mid = [x["ratio"] for x in rows if x["status_id"] == status and x["ratio"] and 1 < x["floor"] < x["total_floors"]]
        show("middle floors (check: 0%)", mid)
        f1 = [x for x in rows if x["status_id"] == status and x["floor"] == 1 and x["ratio"]]
        show("all first floors", [x["ratio"] for x in f1])
        by = collections.defaultdict(list)
        for x in f1:
            by[kind(cache.get(str(x["id"])))].append(x["ratio"])
        for k, v in sorted(by.items(), key=lambda kv: -len(kv[1])):
            show(str(k), v)
        out = collections.defaultdict(list)
        for x in f1:
            if kind(cache.get(str(x["id"]))) in ("private_outdoor", "private_outdoor_in_area"):
                k, r = outdoor_ratio(x)
                out[k].append(r)
        for k, v in out.items():
            show("  own outdoor: " + k, v)


if __name__ == "__main__":
    rows = market()
    first = [x for x in rows if x["floor"] == 1]
    if "--photos" in sys.argv:
        photo_sample(rows, 300, 200)
        analyse_photos(rows)
        sys.exit()
    if "--analyse" not in sys.argv:
        classify(first)
        outdoor_areas(first)
    analyse(rows)
    analyse_photos(rows)

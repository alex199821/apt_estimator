# The building's identity from listing descriptions (Gemini Flash Lite): complex name and spellings, developer,
# house number, block. Cached by listing ID in data/building_names.json.
import json, os, sys, threading
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from pydantic import BaseModel, Field
ROOT = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT / "src"))
from dotenv import load_dotenv; load_dotenv(ROOT / ".env", override=False)
from apartment_estimator.model import get_model
CACHE = ROOT / "data/building_names.json"
cache = json.loads(CACHE.read_text()) if CACHE.exists() else {}
lock = threading.Lock()

class Building(BaseModel):
    n: int = Field(description="the listing's number in the list")
    complex_name: str | None = Field(description="The residential complex or building project's own name as the listing names it (e.g. 'Lisi Veranda', 'Archi Alley', 'Filigree', 'Dirsi', 'Axis Chavchavadze'), written in Latin letters; null if the listing names none. Not a street, district, metro station, school, shop or landmark.")
    name_variants: list[str] = Field(description="Every spelling of that complex name that appears in the text, exactly as written (Georgian, English, Russian), plus its Latin and Georgian forms; empty if no name")
    developer: str | None = Field(description="Developer company named, if any")
    house_number: str | None = Field(description="The building's house number on its street if the text gives one (e.g. '19', '43a'), else null")
    block: str | None = Field(description="Block / building / corpus number within the complex if given, else null")

class Batch(BaseModel):
    items: list[Building]

PROMPT = ("Below are descriptions of apartments for sale in Tbilisi, each with its address. For each, identify the "
          "building: the residential complex's own name if one is named, the developer, the house number and the "
          "block. Only use what the text says; do not guess.\n\n")

def save():
    # Flats are priced side by side: each save has its own temporary file, or one takes away the other's
    tmp = CACHE.with_name(f"{CACHE.name}.{os.getpid()}.{threading.get_ident()}.tmp"); tmp.write_text(json.dumps(cache, ensure_ascii=False)); tmp.replace(CACHE)

def extract(rows, model, threads=8):
    """rows: [(listing_id, address, text)] -> fills the cache (saved every 50 batches, so a stopped run resumes)."""
    todo = [r for r in rows if str(r[0]) not in cache]
    batches = [todo[i:i + 20] for i in range(0, len(todo), 20)]
    done = [0]
    def one(b):
        body = "\n\n".join(f"[{n}] address: {a or '-'}\n{(t or '')[:900]}" for n, (_, a, t) in enumerate(b, 1))
        try:
            out = model.with_structured_output(Batch).invoke(PROMPT + body)
        except Exception as e:
            print("batch failed:", type(e).__name__, str(e)[:100], flush=True); return
        with lock:
            for it in out.items:
                if 1 <= it.n <= len(b):
                    cache[str(b[it.n - 1][0])] = it.model_dump(exclude={"n"})
            done[0] += 1
            if done[0] % 50 == 0:
                save(); print(f"   {done[0]}/{len(batches)} batches", flush=True)
    with ThreadPoolExecutor(threads) as pool:
        list(pool.map(one, batches))
    save()
    return {str(r[0]): cache.get(str(r[0])) for r in rows}

def crawl_rows(status_id=2):
    """Every listing of the full crawl in new buildings (status 2), reposts dropped as in scripts/street_levels.py."""
    import gzip
    seen, rows = set(), []
    for x in json.loads(gzip.decompress((ROOT / "data/market_full.json.gz").read_bytes()))["listings"]:
        key = (x["urban_id"], x["street_id"], round(x["area"] or 0), x["floor"], x["total_floors"], round(x["usd"] or 0, -3))
        if key in seen or x.get("status_id") != status_id: continue
        seen.add(key); rows.append((x["id"], x.get("address"), x.get("text")))
    return rows

if __name__ == "__main__":
    model = get_model(name="google_genai:gemini-3.5-flash-lite", timeout=120)
    if "--crawl" in sys.argv:   # the complex directory: every new-building listing in the crawl
        rows = crawl_rows()
        print(f"new-building listings: {len(rows):,}; to read: {sum(str(r[0]) not in cache for r in rows):,}", flush=True)
        got = extract(rows, model, threads=12)
        print(f"read {sum(1 for v in got.values() if v):,}; complex named in {sum(1 for v in got.values() if v and v.get('complex_name')):,}")
        sys.exit()
    A = {a["blind_key"]: a for a in json.load(open(ROOT / "data/bank_valuations.json"))["apartments"]}
    B = json.load(open(ROOT / "data/apartments_blind.json"))["apartments"]
    rows = [(A[b["key"]]["id"], b["location"]["address"], " ".join(str(v or "") for v in b["description"].values())) for b in B]
    got = extract(rows, model)
    named = {k: v for k, v in got.items() if v and v.get("complex_name")}
    print(f"test flats: {len(got)}, read {sum(1 for v in got.values() if v)}; complex named in {len(named)}; house number in {sum(1 for v in got.values() if v and v.get('house_number'))}")
    for b in B:
        v = got.get(str(A[b["key"]]["id"]))
        if v and (v.get("complex_name") or v.get("house_number")):
            print(f"   {b['key']} {str(b['location']['neighbourhood']):<18} {str(v.get('complex_name')):<28} no. {str(v.get('house_number')):<6} block {str(v.get('block')):<6} dev {v.get('developer')} | {v.get('name_variants')}")

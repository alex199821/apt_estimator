# How much does a new building's class and era move its asking price? (11 Dec 2026)
# The blind test leans +7% on economy-class buildings and -6% on business class (classes judged from each test
# flat's photos by scripts/photo_era.py): we price every new building like its neighbourhood's average. This
# measures the gap on the market instead of fitting it on the test flats: a random sample of new-building
# listings from the crawl, each one's photos judged with the same prompt and model, its asking $/m2 against the
# median of its neighbourhood, condition and size band (floor factor applied, reposts merged, as street levels).
#     uv run python scripts/measure_building_class.py --sample 500   # read and judge (cached), then analyse
#     uv run python scripts/measure_building_class.py                 # analyse the cached judgements only
import argparse, collections, gzip, json, random, statistics as st, sys, threading
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src")); sys.path.insert(0, str(ROOT / "scripts"))
from dotenv import load_dotenv; load_dotenv(ROOT / ".env", override=False)
from apartment_estimator import myhome, photos
from apartment_estimator.estimate import floor_factor, size_band
from apartment_estimator.model import get_model
from photo_era import Era, PROMPT

OUT = ROOT / "data/photo_era_market.json"
MAX_PHOTOS = 12


def market():
    """New-building listings with their price against their cell (reposts merged, as scripts/street_levels.py)."""
    crawl = json.loads(gzip.decompress((ROOT / "data/market_full.json.gz").read_bytes()))["listings"]
    seen, rows = set(), []
    for x in crawl:
        key = (x["urban_id"], x["street_id"], round(x["area"] or 0), x["floor"], x["total_floors"], round(x["usd"] or 0, -3))
        if key in seen or not x.get("usd_m2") or x.get("price_from") or (x.get("floor") or 0) <= 0:
            continue
        seen.add(key)
        rows.append({**x, "per_m2": x["usd_m2"] / floor_factor(x["floor"], x["total_floors"])})
    cells = collections.defaultdict(list)
    for x in rows:
        cells[(x["urban_id"], x["status_id"], x["condition_id"], size_band(x["area"]))].append(x["per_m2"])
    med = {k: st.median(v) for k, v in cells.items() if len(v) >= 5}
    out = {}
    for x in rows:
        m = med.get((x["urban_id"], x["status_id"], x["condition_id"], size_band(x["area"])))
        if m and x["status_id"] == 2:
            out[x["id"]] = {**x, "ratio": x["per_m2"] / m}
    return out


def judge(sample):
    done = json.loads(OUT.read_text()) if OUT.exists() else {}
    todo = [i for i in sample if str(i) not in done]
    print(f"{len(sample)} listings in the sample; {len(todo)} to judge", flush=True)
    client, model, lock = myhome.Client(), get_model(timeout=120), threading.Lock()

    def one(lid):
        try:
            statement = client.listing(lid)
            urls = [i.get("large") for i in statement.get("images") or [] if isinstance(i, dict) and i.get("large")]
            images = [photos._download(u) for u in urls[:MAX_PHOTOS]]
            if not images:
                return lid, {"error": "no photos"}
            content = [{"type": "text", "text": PROMPT}] + [{"type": "image_url", "image_url": {"url": i}} for i in images]
            return lid, model.with_structured_output(Era).invoke([{"role": "user", "content": content}]).model_dump()
        except Exception as e:
            return lid, {"error": f"{type(e).__name__}: {str(e)[:100]}"}

    with ThreadPoolExecutor(8) as pool:
        for n, (lid, out) in enumerate(pool.map(one, todo), 1):
            with lock:
                done[str(lid)] = out
                if n % 25 == 0 or n == len(todo):
                    OUT.write_text(json.dumps(done, ensure_ascii=False))
                    print(f"  {n}/{len(todo)} judged", flush=True)
    return done


def analyse(rows, done):
    random.seed(0)
    got = [(rows[int(i)], j) for i, j in done.items() if int(i) in rows and "error" not in j]
    print(f"\n{len(got)} listings judged (errors: {sum('error' in j for j in done.values())})")
    for field in ("building_class", "era"):
        groups = collections.defaultdict(list)
        for x, j in got:
            groups[j[field]].append(x["ratio"])
        base = st.median(groups.get("comfort" if field == "building_class" else "2013-2019", [1.0]))
        print(f"\n{field} (against the neighbourhood, condition and size-band median; 95% range by bootstrap)")
        for v, rs in sorted(groups.items(), key=lambda kv: -len(kv[1])):
            boots = sorted(st.median(random.choices(rs, k=len(rs))) for _ in range(2000))
            print(f"  {v:<14} {len(rs):4} listings: {st.median(rs) - 1:+6.1%} ({boots[50] - 1:+.1%} to {boots[1950] - 1:+.1%})"
                  f"   vs {'comfort' if field == 'building_class' else '2013-2019'}: {st.median(rs) / base - 1:+6.1%}")


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--sample", type=int, default=0, help="judge this many random new-building listings")
    a = p.parse_args()
    rows = market()
    test_ids = {i for x in json.loads((ROOT / "data/bank_valuations.json").read_text())["apartments"]
                for i in [x["id"], *x.get("duplicate_listings", [])]}
    if a.sample:
        pool = sorted(i for i in rows if i not in test_ids)
        random.seed(11)
        judge(random.sample(pool, a.sample))
    analyse(rows, json.loads(OUT.read_text()) if OUT.exists() else {})

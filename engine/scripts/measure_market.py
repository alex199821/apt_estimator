"""Does the number of bedrooms change an apartment's $/m2 at the same size? And how does $/m2 change with size?

Reads live myhome.ge listings in the neighbourhoods of the blind test (search pages only, no model calls),
keeps a compact copy in data/market_sample.json, and compares asking $/m2 between flats in the same
neighbourhood, building type (old/new) and condition.

    uv run python scripts/measure_market.py            # read the listings, then analyse
    uv run python scripts/measure_market.py --analyse  # analyse the saved copy only

Bedrooms are counted as: 1 room in total -> studio (sellers tick "1 bedroom" on studios too); otherwise the
seller's bedroom count; if missing, rooms - 1 (myhome's room count includes the living room).
"""
from concurrent.futures import ThreadPoolExecutor
import argparse
import json
import math
from pathlib import Path
import statistics as st
import sys
import time

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from apartment_estimator import myhome  # noqa: E402
from apartment_estimator.estimate import BEDROOM_CATEGORIES as CATEGORIES, SIZE_BANDS, bedroom_category, size_band  # noqa: E402

OUT = Path(__file__).resolve().parents[1] / "data" / "market_sample.json"
NEIGHBOURHOODS = ["saburtalo", "vake", "didi digomi", "didube", "nutsubidze plateau", "chugureti", "lisi lake",
                  "nadzaladevi", "vazisubani", "ortachala", "digomi", "sop. dighomi", "varketili", "avlabari",
                  "temqa", "mtatsminda", "mukhiani", "gldani", "isani", "vashlijvari", "bagebi"]
# Small flats are rarer, so they get a search of their own: otherwise studios would be a handful
SEARCHES = [(20, 55, 3), (55, 250, 3)]  # area from, area to, pages per condition
KEEP = ["id", "urban_id", "urban_name", "status_id", "condition_id", "area", "room", "bedroom", "floor",
        "total_floors", "street_id", "project_id", "price_from", "last_updated"]


def fetch():
    client = myhome.Client()
    sample = json.loads(OUT.read_text()) if OUT.exists() else {}

    def one(name):
        found = {}
        for low, high, pages in SEARCHES:
            for s in client.search(myhome.URBAN_IDS[name], low, high, pages=pages):
                row = {k: s.get(k) for k in KEEP}
                row["usd"], row["usd_m2"] = (s["price"].get("2") or {}).get("price_total"), \
                    (s["price"].get("2") or {}).get("price_square")
                found[s["id"]] = row
        return name, list(found.values())

    started = time.time()
    with ThreadPoolExecutor(2) as pool:  # 2 neighbourhoods x 7 conditions share the client's 8 page slots
        for name, rows in pool.map(one, [n for n in NEIGHBOURHOODS if n not in sample]):
            sample[name] = rows
            OUT.write_text(json.dumps(sample, ensure_ascii=False))
            print(f"{name}: {len(rows)} listings ({time.time() - started:.0f} s)", flush=True)
    return sample


def clean(sample):
    rows, seen = [], set()
    for name, listings in sample.items():
        for s in listings:
            if s["status_id"] not in (1, 2) or not s["usd"] or not s["usd_m2"] or s["usd_m2"] < 300:
                continue
            if s["price_from"] or (s["floor"] or 0) < 1 or not 15 <= (s["area"] or 0) <= 300:
                continue
            category = bedroom_category(s["room"], s["bedroom"])
            if not category:
                continue
            twin = (s["urban_id"], round(s["area"]), s["floor"], s["total_floors"], round(s["usd"], -3))  # reposts of one flat
            if twin in seen:
                continue
            seen.add(twin)
            rows.append({**s, "neighbourhood": name, "building": "old" if s["status_id"] == 1 else "new",
                         "category": category, "band": size_band(s["area"]), "log": math.log(s["usd_m2"])})
    return rows


def solve(a, b):
    # Gaussian elimination, a is n x n: small enough that numpy is not needed
    n = len(b)
    m = [row[:] + [b[i]] for i, row in enumerate(a)]
    for c in range(n):
        p = max(range(c, n), key=lambda r: abs(m[r][c]))
        m[c], m[p] = m[p], m[c]
        for r in range(n):
            if r != c and m[c][c]:
                f = m[r][c] / m[c][c]
                m[r] = [x - f * y for x, y in zip(m[r], m[c])]
    return [m[i][n] / m[i][i] if m[i][i] else 0.0 for i in range(n)]


def ols(xs, ys):
    k = len(xs[0])
    a = [[sum(x[i] * x[j] for x in xs) for j in range(k)] for i in range(k)]
    b = [sum(x[i] * y for x, y in zip(xs, ys)) for i in range(k)]
    return solve(a, b)


def backfit(rows, features, rounds=8, trim=0.5):
    """log $/m2 = cell effect (neighbourhood x building x condition) + shared effects (features(row)).
    Alternates: cell means of what the features leave, then least squares of what the cells leave.
    Listings more than `trim` (log) from their fit are left out of the next round."""
    coef = [0.0] * len(features(rows[0]))
    use = rows
    for _ in range(rounds):
        cells = {}
        for r in use:
            cells.setdefault(cell(r), []).append(r["log"] - dot(coef, features(r)))
        effect = {c: st.mean(v) for c, v in cells.items() if len(v) >= 5}
        fit_rows = [r for r in use if cell(r) in effect]
        coef = ols([features(r) for r in fit_rows], [r["log"] - effect[cell(r)] for r in fit_rows])
        use = [r for r in rows if cell(r) in effect and abs(r["log"] - effect[cell(r)] - dot(coef, features(r))) < trim]
    return coef, len(use)


def cell(r):
    return (r["urban_id"], r["building"], r["condition_id"])


def dot(a, b):
    return sum(x * y for x, y in zip(a, b))


def pct(log_gap):
    return f"{math.exp(log_gap) - 1:+.1%}"


def analyse(sample):
    rows = clean(sample)
    print(f"\n{sum(len(v) for v in sample.values())} listings read, {len(rows)} kept "
          f"(old/new building, real price, category known, reposts merged)\n")

    print("Listings by size band and bedrooms")
    print(f"{'':>8}" + "".join(f"{c:>13}" for c in CATEGORIES))
    for _, _, band in SIZE_BANDS:
        print(f"{band:>8}" + "".join(f"{sum(r['band'] == band and r['category'] == c for r in rows):>13}"
                                     for c in CATEGORIES))

    # Each listing against the typical $/m2 of its own neighbourhood, building type and condition
    cells = {}
    for r in rows:
        cells.setdefault(cell(r), []).append(r["log"])
    typical = {c: st.median(v) for c, v in cells.items() if len(v) >= 8}
    scored = [{**r, "gap": r["log"] - typical[cell(r)]} for r in rows if cell(r) in typical]
    print(f"\n$/m2 against similar flats (same neighbourhood, building type and condition): median gap, "
          f"{len(scored)} listings.\nSame size, different bedrooms: read across a row.")
    print(f"{'m2':>8}" + "".join(f"{c:>15}" for c in CATEGORIES))
    for low in range(20, 170, 10):
        line = f"{f'{low}-{low + 10}':>8}"
        for c in CATEGORIES:
            gaps = [r["gap"] for r in scored if low <= r["area"] < low + 10 and r["category"] == c]
            line += f"{(pct(st.median(gaps)) + f' n={len(gaps)}') if len(gaps) >= 8 else '':>15}"
        print(line)

    for building in ("all", "old", "new"):
        part = [r for r in rows if building == "all" or r["building"] == building]
        dummies = CATEGORIES[:1] + CATEGORIES[2:]  # against 1 bedroom

        def features(r):
            return [1.0, math.log(r["area"] / 60)] + [1.0 if r["category"] == c else 0.0 for c in dummies]
        coef, used = backfit(part, features)
        print(f"\nModel, {building} buildings ({used} listings): same neighbourhood, building type and condition")
        print(f"  size: each doubling of m2 changes $/m2 by {pct(coef[1] * math.log(2))} "
              f"(+10 m2 at 60 m2: {pct(coef[1] * math.log(70 / 60))})")
        print("  bedrooms, against a 1-bedroom of the same m2: "
              + ", ".join(f"{c} {pct(v)}" for c, v in zip(dummies, coef[2:])))

        def band_features(r):
            return ([1.0] + [1.0 if r["band"] == b else 0.0 for _, _, b in SIZE_BANDS[:1] + SIZE_BANDS[2:]]
                    + [1.0 if r["category"] == c else 0.0 for c in dummies])
        coef, _ = backfit(part, band_features)
        bands = [b for _, _, b in SIZE_BANDS[:1] + SIZE_BANDS[2:]]
        print("  size bands, against 50-65 m2 with the same bedrooms: "
              + ", ".join(f"{b} {pct(v)}" for b, v in zip(bands, coef[1:1 + len(bands)])))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--analyse", action="store_true", help="analyse data/market_sample.json only")
    args = parser.parse_args()
    analyse(json.loads(OUT.read_text()) if args.analyse else fetch())

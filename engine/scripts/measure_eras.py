"""Does the era of an old building change its $/m2? myhome's "project type" says it (Italian courtyard houses
before 1921, Khrushchev blocks of the 1960s, Czech/Moscow/Lviv blocks of the 1970s-80s...), but only on a
listing's own page. The search filters by it (project_types=<id>, checked 10 Dec 2026: 15 of 15 listings
matched their page), so one search per type labels every old-building listing in a neighbourhood.

    uv run python scripts/measure_eras.py            # read the listings, then analyse
    uv run python scripts/measure_eras.py --analyse  # analyse the saved copy only

Condition comes from data/market_sample.json (scripts/measure_market.py), matched by listing ID.
"""
from concurrent.futures import ThreadPoolExecutor
import argparse
import json
import math
from pathlib import Path
import re
import statistics as st
import sys
import time

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from apartment_estimator import myhome  # noqa: E402
from apartment_estimator.estimate import size_band  # noqa: E402
from measure_market import NEIGHBOURHOODS, OUT as MARKET  # noqa: E402

OUT = Path(__file__).resolve().parents[1] / "data" / "market_eras.json"
# myhome project_types (from the site's own list, 10 Dec 2026); the developer brands and villas are left out
TYPES = {17: "Italian", 6: "City", 4: "Krushov", 5: "Czech", 7: "Moscow", 1: "Lviv", 2: "Kavlashvili",
         3: "Tukhareli", 18: "Leningrad", 8: "Non-standard", 11: "Dormitory", 9: "Duplex"}
PAGES = 3
WORDS = {"Stalin-era": ["stalin", "სტალინ"], "historic": ["histor", "ისტორი", "xix", "19th"],
         "high ceilings": ["high ceiling", "მაღალი ჭერ", "ჭერის სიმაღლე 3", "ceiling height 3"]}


def fetch():
    client = myhome.Client()
    sample = json.loads(OUT.read_text()) if OUT.exists() else {}

    def one_type(name, pid):
        params = {"deal_types": 1, "real_estate_types": 1, "cities": 1, "currency_id": 2, "statuses": 1,
                  "urbans": myhome.URBAN_IDS[name], "area_from": 20, "area_to": 250, "project_types": pid}
        found = []
        for page in range(1, PAGES + 1):
            rows = myhome.parse_search(client.get("/en/real-estate/", {**params, "page": page}))
            for s in rows:
                usd = (s["price"].get("2") or {})
                found.append({"id": s["id"], "project_type_id": pid, "urban_id": s.get("urban_id"),
                              "status_id": s.get("status_id"), "area": s.get("area"), "floor": s.get("floor"),
                              "total_floors": s.get("total_floors"), "usd": usd.get("price_total"),
                              "usd_m2": usd.get("price_square"), "price_from": s.get("price_from"),
                              "text": re.sub(r"<[^>]+>", " ", s.get("comment") or "")[:600].lower()})
            if len(rows) < 24:
                break
        return found

    def one(name):
        with ThreadPoolExecutor(4) as pool:
            batches = list(pool.map(lambda pid: one_type(name, pid), TYPES))
        return name, [s for b in batches for s in b]

    started = time.time()
    with ThreadPoolExecutor(2) as pool:
        for name, rows in pool.map(one, [n for n in NEIGHBOURHOODS if n not in sample]):
            sample[name] = rows
            OUT.write_text(json.dumps(sample, ensure_ascii=False))
            print(f"{name}: {len(rows)} old-building listings ({time.time() - started:.0f} s)", flush=True)
    return sample


def analyse(sample):
    condition = {s["id"]: s["condition_id"] for rows in json.loads(MARKET.read_text()).values() for s in rows}
    rows, seen, twins = [], set(), set()
    for name, listings in sample.items():
        for s in listings:
            if s["id"] in seen or s["status_id"] != 1 or not s["usd_m2"] or s["usd_m2"] < 300 or s["price_from"]:
                continue
            seen.add(s["id"])
            if not s["area"] or not s["floor"] or s["floor"] < 1 or s["id"] not in condition:
                continue
            twin = (s["urban_id"], round(s["area"]), s["floor"], s["total_floors"], round(s["usd"], -3))
            if twin in twins:
                continue
            twins.add(twin)
            rows.append({**s, "condition_id": condition[s["id"]], "log": math.log(s["usd_m2"]),
                         "cell": (s["urban_id"], condition[s["id"]], size_band(s["area"]))})
    labelled = sum(len(v) for v in sample.values())
    print(f"\n{labelled} old-building listings read; {len(rows)} with their condition known (from the market "
          f"sample) and reposts merged\n")
    cells = {}
    for r in rows:
        cells.setdefault(r["cell"], []).append(r["log"])
    mean = {c: st.mean(v) for c, v in cells.items() if len(v) >= 6}
    use = [r for r in rows if r["cell"] in mean]
    for r in use:
        r["gap"] = max(-0.6, min(0.6, r["log"] - mean[r["cell"]]))

    def line(name, part):
        if len(part) >= 15:
            g = [r["gap"] for r in part]
            floors = st.median(r["total_floors"] for r in part if r["total_floors"])
            print(f"  {name:<34} {math.exp(st.mean(g)) - 1:+6.1%}  n={len(part):4}  "
                  f"(typical building: {floors:.0f} floors)")

    print("Old buildings, $/m2 against flats in the same neighbourhood, condition and size band:")
    for pid, name in TYPES.items():
        line(f"{name} ({pid})", [r for r in use if r["project_type_id"] == pid])
    print("\nNon-standard old buildings, by building height:")
    ns = [r for r in use if r["project_type_id"] == 8]
    for low, high in ((1, 3), (4, 5), (6, 8), (9, 12), (13, 99)):
        line(f"{low}-{high} floors", [r for r in ns if r["total_floors"] and low <= r["total_floors"] <= high])
    print("\nOld buildings whose description says:")
    for label, words in WORDS.items():
        line(label, [r for r in use if any(w in r["text"] for w in words)])
    print("\nBy neighbourhood, Italian / City / Krushov / late-Soviet blocks (Czech, Moscow, Lviv, Kavlashvili):")
    late = {5, 7, 1, 2, 3, 18}
    by_name = {myhome.URBAN_IDS[n]: n for n in NEIGHBOURHOODS}
    for uid, name in by_name.items():
        part = [r for r in use if r["urban_id"] == uid]

        def g(ids):
            x = [r["gap"] for r in part if r["project_type_id"] in ids]
            return f"{math.exp(st.mean(x)) - 1:+.0%} (n={len(x)})" if len(x) >= 8 else "-"
        print(f"  {name:<20} {g({17}):>14} {g({6}):>14} {g({4}):>14} {g(late):>14}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--analyse", action="store_true", help="analyse data/market_eras.json only")
    args = parser.parse_args()
    analyse(json.loads(OUT.read_text()) if args.analyse else fetch())

"""Build data/complexes.json: Tbilisi residential complexes from the full crawl (scripts/crawl_market.py), with the
complex names Gemini read from each new-building listing (scripts/building_names.py --crawl), and each listing's
asking level against its neighbourhood for the same building type, condition and size band (as street levels).
See src/apartment_estimator/complexes.py.

    uv run python scripts/complex_directory.py
"""
from collections import Counter, defaultdict
from datetime import date
import gzip
import json
from pathlib import Path
import statistics as st
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from apartment_estimator import complexes  # noqa: E402
from apartment_estimator.estimate import _plain, floor_factor, size_band  # noqa: E402

MIN_CELL = 5


def build():
    crawl = json.loads(gzip.decompress((ROOT / "data/market_full.json.gz").read_bytes()))
    names = json.loads((ROOT / "data/building_names.json").read_text())
    seen, rows = set(), []
    for x in crawl["listings"]:  # reposts: same neighbourhood, street, m2, floor, floors and price to $1,000
        key = (x["urban_id"], x["street_id"], round(x["area"] or 0), x["floor"], x["total_floors"], round(x["usd"] or 0, -3))
        if key in seen or not x.get("usd_m2") or x.get("price_from") or (x.get("floor") or 0) <= 0:
            continue
        seen.add(key)
        rows.append({**x, "per_m2": x["usd_m2"] / floor_factor(x["floor"], x["total_floors"])})
    cells = defaultdict(list)
    for x in rows:
        cells[(x["urban_id"], x["status_id"], x["condition_id"], size_band(x["area"]))].append(x["per_m2"])
    medians = {k: st.median(v) for k, v in cells.items() if len(v) >= MIN_CELL}

    # A developer with many projects is not a complex ("Archi": Archi Isani, Archi Alley, Archi Wood...)
    by_dev = defaultdict(set)
    for v in names.values():
        d = complexes.spelling(v.get("developer"))
        if d and v.get("complex_name"):
            by_dev[d].add(complexes.spelling(v["complex_name"], None, v.get("name_variants") or []))
    dev_count = Counter(complexes.spelling(v.get("developer")) for v in names.values() if v.get("developer"))
    brands = sorted(d for d, cs in by_dev.items() if dev_count[d] >= 50 and len(cs - {d, None}) >= 3)
    named = []
    for x in rows:
        info = names.get(str(x["id"]))
        if x["status_id"] != 2 or not info or not info.get("complex_name"):
            continue
        p = complexes.spelling(info["complex_name"], info.get("developer"), info.get("name_variants") or [])
        if p and p not in brands:
            m = medians.get((x["urban_id"], x["status_id"], x["condition_id"], size_band(x["area"])))
            named.append((x, p, info["complex_name"], round(x["per_m2"] / m, 4) if m else None))
    count = Counter(p for _, p, _, _ in named)
    canon, roots = {}, []
    for q in sorted(count, key=lambda q: -count[q]):  # the most common spelling is the complex's key
        canon[q] = next((p for p in roots if complexes.same_name(p, q)), q)
        if canon[q] == q:
            roots.append(q)
    out = defaultdict(lambda: {"name": None, "listings": []})
    labels = defaultdict(Counter)
    for x, p, label, ratio in named:
        c = out[canon[p]]
        c["listings"].append([x["id"], x["urban_id"], x.get("street_id"), x["area"], x["floor"], x["total_floors"],
                              x["usd"], ratio, _plain(x.get("text"))[:600]])
        labels[canon[p]][label] += 1
    for k, c in out.items():
        c["name"] = labels[k].most_common(1)[0][0]
    data = {"built": date.today().isoformat(), "crawled": crawl["crawled"], "brands": brands,
            "complexes": {k: v for k, v in out.items() if len(v["listings"]) >= 2},
            "spellings": {q: k for q, k in canon.items() if len(out[k]["listings"]) >= 2}}
    complexes.TABLE.write_text(json.dumps(data, ensure_ascii=False))
    complexes.table.cache_clear()
    sizes = [len(v["listings"]) for v in data["complexes"].values()]
    print(f"developers' names, not complexes: {', '.join(brands)}")
    print(f"{len(named):,} new-building listings name a complex; {len(sizes):,} complexes with 2+ listings "
          f"({sum(s >= 20 for s in sizes)} with 20+) -> {complexes.TABLE}")
    for k in sorted(data["complexes"], key=lambda k: -len(data["complexes"][k]["listings"]))[:8]:
        c = data["complexes"][k]
        r = [x[7] for x in c["listings"] if x[7]]
        print(f"   {c['name']:<26} {len(c['listings']):4} listings, asks {st.median(r) - 1:+.0%} vs its neighbourhood")


if __name__ == "__main__":
    build()

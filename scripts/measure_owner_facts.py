"""How much the owner's facts (balcony, commercial status, year built) move asking $/m2, measured in the full
crawl as street levels are (scripts/street_levels.py): each listing's $/m2 (floor-adjusted) against its
neighbourhood's median for the same building type, condition and size band; reposts merged. Each fact is read
from the seller's text; the gap is the median ratio of listings with the fact against those without, in the same
cells, and also after the street's own level (leave-one-out), so a fact common on dear streets is not credited
with the street's price.

    uv run python scripts/measure_owner_facts.py
"""
from collections import defaultdict
import gzip
import json
from pathlib import Path
import random
import re
import statistics as st
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from apartment_estimator.estimate import floor_factor, size_band  # noqa: E402

DATA = Path(__file__).resolve().parents[1] / "data"
MIN_CELL = 5

NO_BALCONY = re.compile(r"\b(no|without|lacks?|does not have|doesn't have|has no)\s+(a\s+)?(balcony|balconies)\b"
                        r"|უაივნო|აივნის გარეშე|აივანი\s+არ\s+(აქვს|არის)", re.I)
BALCONY = re.compile(r"balcon|loggia|აივან|ლოჯი", re.I)
TWO_BALCONIES = re.compile(r"\b(2|two|3|three|4|four)\s+(large\s+|big\s+|spacious\s+)?(balconies|loggias)\b", re.I)
TERRACE = re.compile(r"terrace|ტერას", re.I)
COMMERCIAL = re.compile(r"(commercial|non-residential|non residential)\s+status|status\s*(is|:|-)?\s*(commercial|non-residential)"
                        r"|registered as (a\s+)?(commercial|non-residential)|non-residential\s+(space|premises|area|property)"
                        r"|არასაცხოვრებელ|კომერციული\s+სტატუს", re.I)
APARTHOTEL = re.compile(r"apart[\s-]?hotel|aparthotel|hotel[\s-]type|აპარტ[\s-]?სასტუმრ|აპარტჰოტელ", re.I)
YEAR = re.compile(r"(?:built|constructed|completed|commissioned|construction|finished|erected)\s+(?:in\s+|year\s+)?"
                  r"((?:19[3-9]|20[0-2])\d)|((?:19[3-9]|20[0-2])\d)\s*(?:year\s+)?(?:of\s+)?(?:construction|built)"
                  r"|((?:19[3-9]|20[0-2])\d)\s*წლის\s+(?:აშენებ|აგებ)", re.I)


def year(text):
    m = YEAR.search(text or "")
    y = m and int(next(g for g in m.groups() if g))
    return y if y and 1930 <= y <= 2027 else None


def rows():
    crawl = json.loads(gzip.decompress((DATA / "market_full.json.gz").read_bytes()))
    seen, out = set(), []
    for x in crawl["listings"]:
        key = (x["urban_id"], x["street_id"], round(x["area"] or 0), x["floor"], x["total_floors"], round(x["usd"] or 0, -3))
        if key in seen or not x.get("usd_m2") or x.get("price_from") or (x.get("floor") or 0) <= 0:
            continue
        seen.add(key)
        out.append({**x, "per_m2": x["usd_m2"] / floor_factor(x["floor"], x["total_floors"])})
    cells = defaultdict(list)
    for x in out:
        x["cell"] = (x["urban_id"], x["status_id"], x["condition_id"], size_band(x["area"]))
        cells[x["cell"]].append(x["per_m2"])
    med = {k: st.median(v) for k, v in cells.items() if len(v) >= MIN_CELL}
    out = [x for x in out if x["cell"] in med]
    for x in out:
        x["ratio"] = x["per_m2"] / med[x["cell"]]
    streets = defaultdict(list)  # street level without the listing itself: (sum of logs, n)
    for x in out:
        if x.get("street_id"):
            streets[(x["urban_id"], x["street_id"])].append(x)
    for xs in streets.values():
        logs = [__import__("math").log(x["ratio"]) for x in xs]
        tot = sum(logs)
        for x, lg in zip(xs, logs):
            n = len(xs) - 1
            # shrunk toward 1 like the street factor: (sum + 0) / (n + 3)
            x["street"] = __import__("math").exp((tot - lg) / (n + 3)) if n else 1.0
    for x in out:
        x.setdefault("street", 1.0)
        t = x.get("text") or ""
        x["has_text"] = len(t) > 40
        x["no_balcony"] = bool(NO_BALCONY.search(t))
        x["balcony"] = bool(BALCONY.search(t)) and not x["no_balcony"]
        x["two_balconies"] = bool(TWO_BALCONIES.search(t))
        x["terrace"] = bool(TERRACE.search(t))
        x["commercial"] = bool(COMMERCIAL.search(t))
        x["aparthotel"] = bool(APARTHOTEL.search(t))
        x["year"] = year(t)
    return out


def gap(xs, tagged, base, street=False, boot=400):
    """Median ratio of tagged listings / median ratio of base listings, matched by cell (each tagged listing
    against its own cell's base median), with a bootstrap 95% range."""
    f = (lambda x: x["ratio"] / x["street"]) if street else (lambda x: x["ratio"])
    by_cell = defaultdict(list)
    for x in xs:
        if base(x):
            by_cell[x["cell"]].append(f(x))
    cell_med = {k: st.median(v) for k, v in by_cell.items() if len(v) >= 3}
    r = [f(x) / cell_med[x["cell"]] for x in xs if tagged(x) and x["cell"] in cell_med]
    if len(r) < 5:
        return len(r), None, None, None
    rng = random.Random(0)
    bs = sorted(st.median(rng.choices(r, k=len(r))) for _ in range(boot))
    return len(r), st.median(r) - 1, bs[int(boot * .025)] - 1, bs[int(boot * .975)] - 1


def main():
    xs = rows()
    print(f"{len(xs):,} listings after reposts with a yardstick cell; {sum(x['has_text'] for x in xs):,} with a text\n")
    T = lambda x: x["has_text"]
    old = lambda x: x["status_id"] == 1
    new = lambda x: x["status_id"] == 2
    tests = [
        ("no balcony (stated)", lambda x: x["no_balcony"], lambda x: T(x) and not x["no_balcony"]),
        ("balcony mentioned", lambda x: x["balcony"], lambda x: T(x) and not x["balcony"] and not x["no_balcony"]),
        ("no balcony vs balcony mentioned", lambda x: x["no_balcony"], lambda x: x["balcony"]),
        ("2+ balconies vs 1 mentioned", lambda x: x["two_balconies"], lambda x: x["balcony"] and not x["two_balconies"]),
        ("terrace", lambda x: x["terrace"], lambda x: T(x) and not x["terrace"]),
        ("commercial status", lambda x: x["commercial"], lambda x: T(x) and not x["commercial"]),
        ("apart-hotel", lambda x: x["aparthotel"], lambda x: T(x) and not x["aparthotel"]),
    ]
    for kind, sel in (("all", lambda x: True), ("old", old), ("new", new)):
        print(f"== {kind} buildings ==")
        print(f"   {'fact':34s} {'n':>5s}   gap (95%)            after street")
        for name, tag, base in tests:
            n, g, lo, hi = gap(xs, lambda x: sel(x) and tag(x), lambda x: sel(x) and base(x))
            n2, g2, lo2, hi2 = gap(xs, lambda x: sel(x) and tag(x), lambda x: sel(x) and base(x), street=True)
            if g is None:
                print(f"   {name:34s} {n:5d}   too few")
                continue
            print(f"   {name:34s} {n:5d}   {g:+5.1%} ({lo:+5.1%} … {hi:+5.1%})   {g2:+5.1%} ({lo2:+5.1%} … {hi2:+5.1%})")
        print()
    # Year built: new buildings by the year stated, against new buildings with no year stated (same cells).
    print("== year built (stated in the text), against same-type listings with no year ==")
    for kind, sel, bands in (("new", new, [(1990, 2009), (2010, 2014), (2015, 2018), (2019, 2021), (2022, 2023), (2024, 2027)]),
                             ("old", old, [(1930, 1959), (1960, 1979), (1980, 1999), (2000, 2027)])):
        for a, b in bands:
            n, g, lo, hi = gap(xs, lambda x: sel(x) and x["year"] and a <= x["year"] <= b,
                               lambda x: sel(x) and T(x) and not x["year"])
            n2, g2, *_ = gap(xs, lambda x: sel(x) and x["year"] and a <= x["year"] <= b,
                             lambda x: sel(x) and T(x) and not x["year"], street=True)
            print(f"   {kind} {a}-{b}: n={n:4d}  " + (f"{g:+5.1%} ({lo:+5.1%} … {hi:+5.1%})  after street {g2:+5.1%}" if g is not None else "too few"))


if __name__ == "__main__":
    main()

"""Find live myhome.ge listings whose description states a bank valuation, to grow the answer key
(data/bank_valuations.json). The site's search takes a full-text filter, q=<word> (checked 10 Dec 2026:
q=appraised gave 24 of 24 listings with the word), so one search per valuation phrase finds them without
reading every listing.

    uv run python scripts/find_bank_valuations.py            # search, then list the candidates
    uv run python scripts/find_bank_valuations.py --list     # list the saved candidates only

Writes data/valuation_candidates.json. Every figure is then checked by hand (is it a bank valuation, not a price
or a loan? is it recent?) before it goes into scripts/bank_figures.py, as for the first 74 apartments.
"""
from concurrent.futures import ThreadPoolExecutor
import argparse
import json
from pathlib import Path
import re
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from apartment_estimator import myhome  # noqa: E402

DATA = Path(__file__).resolve().parents[1] / "data"
OUT = DATA / "valuation_candidates.json"
QUERIES = ["appraised", "appraisal", "valuation", "valued", "evaluated", "შეფასება", "შეფასებით", "შეფასებულია",
           "შეფასებული", "ბანკის", "ლივო", "livo", "оценка", "оценена"]
MAX_PAGES = 40
SITE_CAP = 120  # the site stops at 5 pages of 24, so a phrase with more is searched again in slices
SLICES = [{"statuses": st, "area_from": lo, "area_to": hi} for st in (1, 2)
          for lo, hi in ((0, 45), (45, 55), (55, 65), (65, 75), (75, 90), (90, 110), (110, 140), (140, 9999))]
KEEP = ["id", "urban_id", "urban_name", "district_name", "address", "street_id", "area", "floor", "total_floors",
        "status_id", "condition_id", "room", "bedroom", "project_id", "last_updated", "price_from"]
VALUATION = re.compile(r"apprais|valuat|valued|evaluat|შეფას|ლივო|livo|оцен", re.I)
BANK = re.compile(r"bank|ბანკ|თიბისი|tbc|bog|საქართველოს ბანკ|liberty|ლიბერთი|halyk|ხალიკ|livo|ლივო|банк", re.I)
OLD = re.compile(r"(\d+|two|three|ორი|სამი)\s*(years?|წლის)\s*(ago|წინ)|20(19|20|21|22|23|24)", re.I)
# Sums of money: 114,000 / 114 000 / 114.000 / 114000 / 114 ათასი / 114k, with $, USD or დოლარ near it
MONEY = re.compile(r"(?<![\d.,])(\d{2,3}(?:[ ,.]\d{3})|\d{5,6})(?![\d])|(?<![\d.,])(\d{2,3})\s?(?:k\b|ათას|тыс)", re.I)


def plain(text):
    return re.sub(r"\s+", " ", re.sub(r"<[^>]+>|&\w+;", " ", text or "")).strip()


def known_ids():
    ids = set()
    for a in json.loads((DATA / "bank_valuations.json").read_text())["apartments"]:
        found = re.findall(r"\d{6,}", a.get("url") or "")
        ids |= {int(found[-1])} if found else set()
        ids |= {int(d) for d in a.get("duplicate_listings", [])}
    return ids


def fetch():
    client = myhome.Client()

    def one(q, extra=None):
        found, seen = [], set()
        params = {"deal_types": 1, "real_estate_types": 1, "cities": 1, "currency_id": 2, "q": q, **(extra or {})}
        for page in range(1, MAX_PAGES + 1):
            try:
                rows = myhome.parse_search(client.get("/en/real-estate/", {**params, "page": page}))
            except Exception as e:  # a bot check or an odd page: keep what this phrase found so far
                print(f"q={q} page {page}: {type(e).__name__}: {e}", flush=True)
                break
            new = [s for s in rows if s["id"] not in seen]
            seen.update(s["id"] for s in new)
            for s in new:
                usd = s["price"].get("2") or {}
                found.append({**{k: s.get(k) for k in KEEP}, "usd": usd.get("price_total"),
                              "usd_m2": usd.get("price_square"), "comment": plain(s.get("comment")), "query": q})
            if len(rows) < 24 or not new:
                break
        if extra is None and len(found) >= SITE_CAP:
            for part in ThreadPoolExecutor(4).map(lambda x: one(q, x), SLICES):
                found += [s for s in part if s["id"] not in seen]
                seen.update(s["id"] for s in part)
        if extra is None:
            print(f"q={q}: {len(found)} listings", flush=True)
        return found

    with ThreadPoolExecutor(4) as pool:
        batches = list(pool.map(one, QUERIES))
    # Keep what earlier runs found: a phrase whose search failed this time (a 502, a bot check) loses nothing.
    merged = {s["id"]: s for s in json.loads(OUT.read_text())} if OUT.exists() else {}
    for b in batches:
        for s in b:
            merged[s["id"]] = s
    OUT.write_text(json.dumps(list(merged.values()), ensure_ascii=False))
    return list(merged.values())


def figures(text, price):
    """(figure, context) for sums of money near a valuation word, the asking price left out."""
    out = []
    for m in MONEY.finditer(text):
        n = int(re.sub(r"\D", "", m.group(1))) if m.group(1) else int(m.group(2)) * 1000
        if not 20_000 <= n <= 3_000_000 or (price and n == price):
            continue
        ctx = text[max(0, m.start() - 120):m.end() + 40]
        if VALUATION.search(ctx):
            out.append((n, ctx))
    return out


def candidates(listings):
    known = known_ids()
    rows = []
    for s in listings:
        if s["id"] in known or s["status_id"] not in (1, 2) or s["price_from"]:
            continue
        figs = figures(s["comment"], s["usd"])
        if not figs:
            continue
        best = max(figs, key=lambda f: bool(BANK.search(f[1])))  # a figure next to a bank's name first
        rows.append({**s, "figure": best[0], "context": best[1], "bank_named": bool(BANK.search(best[1])),
                     "old_valuation": bool(OLD.search(best[1])), "ratio": round(best[0] / s["usd"], 2) if s["usd"] else None})
    return rows


def show(rows):
    print(f"\n{len(rows)} new candidates with a figure next to a valuation word\n")
    for r in sorted(rows, key=lambda r: (r["old_valuation"], not r["bank_named"], r["urban_name"] or "")):
        flags = " ".join(f for f, on in (("OLD?", r["old_valuation"]), ("bank", r["bank_named"])) if on)
        print(f"{r['id']} {r['urban_name']:<18} {r['area']:>6} m² {r['floor']}/{r['total_floors']:<3} "
              f"{'old' if r['status_id'] == 1 else 'new'} ask ${r['usd']:,} figure ${r['figure']:,} "
              f"(x{r['ratio']}) [{flags}]\n    …{r['context']}…")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--list", action="store_true", help="list the saved candidates only")
    args = parser.parse_args()
    listings = json.loads(OUT.read_text()) if args.list else fetch()
    show(candidates(listings))

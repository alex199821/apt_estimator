"""Every flat appraised the way a Livo appraiser does it (the user, 13 Dec 2026): look at the flat, look at the nearest ads and
their photos, reject the wrong ones, keep 3, adjust each within the bank's limits, weigh them. Done by the program's own
AI model; the arithmetic is done here. It never sees the flat's asking price, the bank's figure or our estimate.

    .venv/bin/python data/version_test/livo_style/appraise.py --only apt_002 apt_005   # a trial, worked-on flats only
    .venv/bin/python data/version_test/livo_style/appraise.py                          # the 112
    .venv/bin/python data/version_test/livo_style/appraise.py --holdout                # the 50, only when the user asks

For the set-aside flats only the final number is kept and only totals are printed: no reasons, no list.
"""
import argparse, glob, json, math, re, sys, threading, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from typing import Literal
from pydantic import BaseModel, Field
ROOT = Path(__file__).resolve().parents[3]; HERE = Path(__file__).parent
sys.path[:0] = [str(ROOT / "src"), str(ROOT / "data/version_test/three_tests"), str(ROOT / "data/version_test/room_by_room")]
from langsmith import tracing_context
from apartment_estimator import photos, estimate as E
from apartment_estimator.model import get_model
from compare_rooms import picture, spread
from common3 import load, now

SHORTLIST, OWN_PHOTOS, AD_PHOTOS = 12, 10, 4
BANK = re.compile(r"bank|valu|apprais|ბანკ|შეფას|დაფას|оцен|банк", re.I)
PROMPT = """You are a certified appraiser at Livo in Tbilisi, valuing a flat for a bank mortgage by the market approach. Today is
13 December 2026. You get the flat (facts and photos), then {n} ads of flats for sale nearby (facts, text and photos).

1. Inspect the flat from its photos: how new, how worn and how good the renovation really is, and what kind of building it is in.
   Do not trust the seller's words.
2. Go through the ads and reject the bad ones: photos that contradict the ad (bare concrete called renovated, a building still
   under construction, only drawings), another kind of building or quality that would need too much adjusting, odd prices.
   If the ad's text states another price than the listing, use the one in the text.
3. Keep exactly 3, those that need the least adjusting: the same or a nearby street, like building, size, renovation and floor.
4. Adjust each kept ad's asking price per m2 TO THE FLAT, in %: if the ad is better than the flat, minus; if it is worse, plus; 0 when
   alike. Location; building; renovation (usually 5, 10 or 15); size (a smaller flat asks more per m2); floor; furniture. Bargaining
   (-5%) is added for you. The bank's limits: no single adjustment over 15%, and at most 20% in all for one ad, signs ignored (30%
   only when no better ad exists).
5. Weigh the 3: the closest match most (for example 0.4 / 0.3 / 0.3). The weights add up to 1."""


class Kept(BaseModel):
    ad: int = Field(description="The ad's number in the list")
    price_usd: float = Field(description="The total asking price used, in USD")
    location: float; building: float; renovation: float; size: float; floor: float; furniture: float
    weight: float
    why: str = Field(description="One sentence")


class Report(BaseModel):
    inspection: str = Field(description="Two sentences: the flat's renovation and building as the photos show them")
    rejected: str = Field(description="One or two sentences: which ads were rejected and why")
    kept: list[Kept] = Field(description="Exactly 3 ads")


PARTS = ("location", "building", "renovation", "size", "floor", "furniture")


def facts_of_ads(wanted):
    """listing id -> its fullest saved copy"""
    L = {}
    def walk(o):
        if isinstance(o, dict):
            if o.get("id") and "area" in o and isinstance(o.get("images"), list):
                try: i = int(o["id"])
                except (TypeError, ValueError): i = None
                if i in wanted and len(str(o.get("comment") or "")) + 100 * len(o["images"]) >= len(str(L.get(i, {}).get("comment") or "")) + 100 * len(L.get(i, {}).get("images") or []): L[i] = o
            for v in o.values(): walk(v)
        elif isinstance(o, list):
            for v in o: walk(v)
    for p in glob.glob(str(ROOT / "data/myhome_cache/**/*.json"), recursive=True):
        try: walk(json.loads(Path(p).read_text()))
        except ValueError: pass
    return L


def shortlist(r, L):
    """The nearest ads: same street, kind of finish, building and size (set before any run, not tuned)."""
    i, out = r["inputs"], []
    kind = E.condition_class(i["condition"])
    for c in r["comparable_list"]:
        o = L.get(int(c["id"]))
        if c["outlier"] or not o or len(o["images"]) < 3: continue
        far = abs(math.log(c["area"] / i["area"])) / .1 + (0 if i.get("street_id") and o.get("street_id") == i["street_id"] else 1)
        far += 0 if c["condition"] == kind else .5 if {c["condition"], kind} <= {"new", "old"} else 2
        far += 0 if (o.get("status_id") == 2) == (i["building"] == "new") else .7
        far += 1 if (o.get("floor") == 1) != (i["floor"] == 1) else 0
        out.append((far, int(c["id"]), c, o))
    return [x[2:] for x in sorted(out, key=lambda x: x[:2])[:SHORTLIST]]


def text(o):
    t = re.sub(r"(<[^>]+>|\s)+", " ", str(o.get("comment") or ""))
    return " ".join(s for s in re.split(r"(?<=[.!?])\s", t) if not BANK.search(s))[:700]


def value(report, ads, area):
    """(total USD, problem) from the appraiser's three ads"""
    k = report.kept
    if len(k) != 3 or len({x.ad for x in k}) != 3 or any(not 1 <= x.ad <= len(ads) for x in k): return None, "keep exactly 3 different ads from the list"
    if abs(sum(x.weight for x in k) - 1) > .02: return None, "the weights must add up to 1"
    level = 0
    for x in k:
        c = ads[x.ad - 1][0]; adj = [getattr(x, p) for p in PARTS]
        if any(0 < abs(v) < 1 for v in adj): return None, "write adjustments in percent, e.g. -5 for minus 5%"
        if any(abs(v) > 15 for v in adj): return None, f"ad {x.ad} has an adjustment over 15%"
        if sum(map(abs, adj)) > 30: return None, f"ad {x.ad} is adjusted over 30% in all: keep a closer one"
        if abs(x.price_usd / c["ask_usd"] - 1) > .15: return None, f"ad {x.ad}: the price is not the ad's"
        v = x.price_usd / c["area"] * .95
        for p in adj: v *= 1 + p / 100
        level += x.weight * v
    return round(level * area, -2), None


def appraise(model, r, blind, L):
    ads = shortlist(r, L); a = blind["apartment"]; i = r["inputs"]
    own = sorted(str(f) for f in (ROOT / "data/photos" / r["key"]).glob("*") if f.suffix in photos.IMAGE_TYPES) or blind.get("photos") or []
    if len(ads) < 3: raise ValueError(f"only {len(ads)} ads")
    d = blind["description"]; flat = {"neighbourhood": r["neighbourhood"], "street": i.get("street") or blind["location"].get("address"), "area_m2": i["area"],
        "floor": f"{i['floor']}/{i.get('total_floors')}", "rooms": a.get("rooms"), "bedrooms": a.get("bedrooms"), "building": i["building"],
        **{k: a.get(k) for k in ("project_type", "build_year", "balcony_area_m2", "parking", "heating") if a.get(k)}, "amenities": blind.get("amenities"),
        "ad_text": ((d.get("en") or d.get("ka") or "") if isinstance(d, dict) else d or "")[:1500]}
    content = [{"type": "text", "text": PROMPT.format(n=len(ads)) + "\n\nTHE FLAT:\n" + json.dumps(flat, ensure_ascii=False)}]
    content += [{"type": "image_url", "image_url": {"url": u}} for u in map(picture, spread(own, OWN_PHOTOS)) if u]
    for n, (c, o) in enumerate(ads, 1):
        f = {"street": o.get("address"), "area_m2": c["area"], "floor": c["floor"], "rooms": o.get("room"), "bedrooms": o.get("bedroom"), "building": "new" if o.get("status_id") == 2 else "old",
             "seller_says": {"new": "newly renovated", "old": "old renovation", "white": "white frame", "black": "black frame"}.get(c["condition"]), "asking_usd": c["ask_usd"], "usd_m2": c["ask_usd_m2"],
             "updated": str(o.get("last_updated"))[:10], "text": text(o)}
        content.append({"type": "text", "text": f"\nAD {n}: " + json.dumps(f, ensure_ascii=False)})
        links = [x["large"] for x in o["images"] if isinstance(x, dict) and x.get("large")]
        content += [{"type": "image_url", "image_url": {"url": u}} for u in map(picture, spread([photos.thumbnail(x) for x in links], AD_PHOTOS)) if u]
    msgs, sent = [{"role": "user", "content": content}], 0
    while True:
        out = model.with_structured_output(Report, include_raw=True).invoke(msgs); photos._count("livo", getattr(out["raw"], "usage_metadata", None) or {}); sent += 1
        total, problem = value(out["parsed"], ads, i["area"]) if out["parsed"] else (None, "unreadable answer")
        if total: return total, out["parsed"], ads, sent
        if sent >= 4: raise ValueError(problem)
        msgs = [{"role": "user", "content": content + [{"type": "text", "text": f"\nYour last report was sent back: {problem}. Do the appraisal again."}]}]


def main():
    p = argparse.ArgumentParser(); p.add_argument("--only", nargs="*"); p.add_argument("--holdout", action="store_true"); a = p.parse_args()
    if a.holdout: runs = [r for r in load("2026-12-13_1646_holdout") if 121 <= int(r["key"][4:]) <= 170 and r.get("error_pct") is not None]
    else: runs = [r for r in now() if not a.only or r["key"] in a.only]
    B = json.loads((ROOT / "data/apartments_blind.json").read_text()); B = {x["key"]: x for x in (B if isinstance(B, list) else B["apartments"])}
    L = facts_of_ads({int(c["id"]) for r in runs for c in r["comparable_list"]}); model = get_model(timeout=240, temperature=0)
    path = HERE / ("values_50.json" if a.holdout else "values_trial.json" if a.only else "values_112.json"); done = json.loads(path.read_text()) if path.exists() and not a.only else {}
    lock, t0, failed = threading.Lock(), time.time(), []
    def work(r):
        if r["key"] in done: return
        for attempt in range(3):
            try:
                with tracing_context(enabled=False): total, rep, ads, sent = appraise(model, r, B[r["key"]], L)
                break
            except Exception as ex:
                if attempt == 2: failed.append(f"{type(ex).__name__} {str(ex)[:90]}"); return
                time.sleep(6)
        with lock:
            done[r["key"]] = {"value": total} if a.holdout else {"value": total, "sent": sent, "inspection": rep.inspection, "rejected": rep.rejected, "kept": [x.model_dump() | {"id": ads[x.ad - 1][0]["id"]} for x in rep.kept]}
            path.write_text(json.dumps(done, ensure_ascii=False, indent=1))
            if len(done) % 20 == 0: print(len(done), "done", round(time.time() - t0), "s", flush=True)
    with ThreadPoolExecutor(8) as pool: list(pool.map(work, runs))
    print("flats", len(runs), "priced", sum(r["key"] in done for r in runs), "failed", len(failed), failed[:5], "seconds", round(time.time() - t0), photos.USAGE)


if __name__ == "__main__": main()

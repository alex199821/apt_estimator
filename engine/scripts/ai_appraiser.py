"""An AI appraiser on top of the comparables (11 Dec 2026). The bank figure lands anywhere in a flat's comparables'
spread (bank's percentile within the adjusted comparables: about uniform over the 114 test flats), so their median
cannot place it. A bank appraiser places it: picks the few listings most like the flat (same building, street,
quality) and adjusts for what differs. This asks the model to do that from the flat's facts, description and photo
reading, and each candidate comparable's facts, text, photo reading and price (never the flat's own price).

    uv run python scripts/ai_appraiser.py --run 2026-12-11_1444 [--only apt_003 apt_077] [--workers 8]

Scores the result against the bank figures (read only to score) and saves the answers to
data/ai_appraiser/<run>.json.
"""
import argparse
import json
import statistics as st
import sys
import threading
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from dotenv import load_dotenv
from pydantic import BaseModel, Field

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "scripts"))
load_dotenv(ROOT / ".env", override=False)

import replay as P  # noqa: E402
from apartment_estimator import estimate as E  # noqa: E402
from apartment_estimator.model import get_model  # noqa: E402

BLIND = {a["key"]: a for a in json.loads((ROOT / "data/apartments_blind.json").read_text())["apartments"]}
LEVELS = json.loads((ROOT / "data/photo_levels.json").read_text())
SUBJECT_LEVELS = json.loads((ROOT / "data/photo_levels_subjects.json").read_text())
ERAS = json.loads((ROOT / "data/photo_era_subjects_v2.json").read_text())
FOUND = {}  # blind key -> what the run's research found (its FOUND lines), filled from the run in main
OUT = ROOT / "data/ai_appraiser"
CANDIDATES = 24


class Pick(BaseModel):
    id: int = Field(description="the comparable's listing id")
    weight: float = Field(description="its weight in the final figure; the picks' weights sum to 1")
    adjustment_pct: float = Field(description="percent to add to its adjusted $/m2 for what still differs (location in "
                                  "the neighbourhood, building quality and class, renovation quality, view, layout): "
                                  "+5 if the flat is worth 5% more per m2 than this comparable, -5 if less")
    why: str = Field(description="one sentence: why it is comparable and what the adjustment is for")


class Appraisal(BaseModel):
    picks: list[Pick] = Field(description="the 3 to 6 listings most like the flat, as a bank appraiser would choose")
    usd_m2: float = Field(description="the flat's asking-market $/m2: the picks' adjusted $/m2 after your adjustments, "
                          "weighted")
    reasoning: str = Field(description="two or three sentences: where the flat sits against its comparables, and why")
    position_pct: float = Field(description="where the flat sits among ALL the candidates' adjusted $/m2, from what it "
                                "is (location, building, renovation, floor, view): 0 = as cheap as the cheapest, 50 = "
                                "the middle, 100 = as dear as the dearest")


PROMPT = """You are a bank appraiser in Tbilisi. Value the flat below by the market approach, as Georgian banks do:
choose the 3 to 6 listings that are most like it (the same building or complex first, then the same street, then the
same quality of building and renovation, size and floor), adjust each for what still differs, and weight them.

Each candidate already carries "adjusted_usd_m2": its asking $/m2 adjusted by our rules to the flat's renovation
level, floor and size. Your adjustment_pct is for what those rules miss: the exact location and building (a premium
complex, a worn 2000s block, low-rise against towers), the quality of the renovation and of the building, the view,
the layout. Use the listings' texts and photo readings. Prefer close matches over many; give a different weight
only for a reason.

THE FLAT
{flat}

CANDIDATE COMPARABLES (asking prices; the flat's own listings are not among them)
{candidates}
"""


def flat_text(key, subject):
    b = BLIND[key]
    a = b["apartment"]
    lines = [f"neighbourhood: {b['location']['neighbourhood']}; listed address: {b['location'].get('address')}",
             f"{a['area_m2']} m2, floor {a['floor']}/{a['floors_total']}, {a['building']} building, rooms "
             f"{a.get('rooms')}, bedrooms {a.get('bedrooms')}"]
    lines += [f"{k}: {v}" for k, v in a.items() if v not in (None, "", []) and k not in
              ("area_m2", "floor", "floors_total", "building", "rooms", "bedrooms")]
    if b.get("features"):
        lines.append("features: " + ", ".join(k if v is True else f"{k}: {v}" for k, v in b["features"].items()))
    seen = SUBJECT_LEVELS.get(key) or {}
    if seen:
        lines.append(f"renovation from its photos: {seen.get('level')} ({seen.get('reason')})")
    era = ERAS.get(key)
    if era and a["building"] == "new":
        lines.append(f"building from its photos: {era['era']}, {era['building_class']} class ({era.get('evidence')})")
    if subject.get("complex_name"):
        lines.append(f"complex (from the research): {subject['complex_name']}")
    if subject.get("description_street"):
        lines.append(f"street the description gives: {subject['description_street']}")
    if STREET_CLASS and subject.get("urban_id") and subject.get("street_id"):
        from apartment_estimator import street_peers
        j = street_peers.peers(subject["urban_id"], subject["street_id"]) or {}
        if j.get("known"):
            lines.append(f"its street: {j.get('street_class')}; same-class streets nearby (a buyer here would take "
                         f"a flat there too): " + "; ".join(p["name"] for p in j.get("peers") or []) or "none")
    if FOUND.get(key):
        lines.append("what the research found about the building: " + " | ".join(FOUND[key])[:1500])
    d = b["description"]
    text = "\n".join(x for x in (d.get("en"), d.get("ka")) if x)
    if text:
        lines.append("description: " + text[:1500])
    return "\n".join(lines)


STREET_CLASS = False  # --street-class: label candidates by the judge's same-class streets (street_peers)


def peer_streets(subject):
    """street_id -> the judge's reason, for the flat's same-class nearby streets (when --street-class)."""
    if not (STREET_CLASS and subject.urban_id and subject.street_id):
        return {}
    from apartment_estimator import street_peers
    j = street_peers.peers(subject.urban_id, subject.street_id) or {}
    return {p["street_id"]: p["why"] for p in j.get("peers") or []}


def street_of(subject, listing, peers):
    if bool(subject.street_id) and listing.get("street_id") == subject.street_id:
        return "same street"
    if listing.get("street_id") in peers:
        return f"same-class street nearby ({peers[listing['street_id']]})"
    return "other street of the neighbourhood (not judged the same class)"


def rank(subject, listing, peers=None):
    same_street = bool(subject.street_id) and listing.get("street_id") == subject.street_id
    if peers:
        same_street = same_street or listing.get("street_id") in peers
    same_height = listing.get("total_floors") == subject.total_floors
    same_class = E.condition_class(E.condition_of(listing)) == E.condition_class(subject.condition)
    return (not (same_street and same_height), not same_street, not same_class,
            abs((listing.get("area") or 0) / subject.area - 1))


def candidates(row):
    s = E.Subject(**row["subject"], exclude_ids=set(row["exclude"]))
    listings = P.search(row["urban"], s.area)
    res = E.estimate(listings, s)
    if not res.get("ok"):
        return s, res, []
    by_id = {x["id"]: x for x in listings}
    used = {c["id"]: c for c in res["comparables"] if not c["outlier"]}
    peers = peer_streets(s)
    pool = sorted((by_id[i] for i in used), key=lambda x: rank(s, x, peers))[:CANDIDATES]
    out = []
    for x in pool:
        c = used[x["id"]]
        lv = LEVELS.get(str(x["id"])) or {}
        where = {"street": street_of(s, x, peers)} if STREET_CLASS else \
            {"same_street": bool(s.street_id) and x.get("street_id") == s.street_id}
        out.append({"id": x["id"], "address": x.get("address"), **where,
                    "area_m2": x["area"], "floor": f"{x.get('floor')}/{x.get('total_floors')}",
                    "rooms": x.get("room"), "condition": c["condition"],
                    "photo_reading": (lv.get("description") or "")[:300] or None,
                    "text": (x.get("comment") or "")[:400], "ask_usd_m2": c["ask_usd_m2"],
                    "adjusted_usd_m2": c["adjusted_usd_m2"]})
    return s, res, out


def appraise(row, model):
    s, res, cands = candidates(row)
    if not cands:
        return None
    prompt = PROMPT.format(flat=flat_text(row["key"], row["subject"]),
                           candidates=json.dumps(cands, ensure_ascii=False, indent=0))
    if STREET_CLASS:
        prompt += ("\nEach candidate's \"street\" says whether it is on the flat's own street, on a nearby street "
                   "of the same class (a buyer of this flat would take a flat there too), or on another street of the "
                   "neighbourhood. Prefer the first two; a street of another class (a loud avenue beside a quiet "
                   "street, a back street beside a prime one) needs an adjustment for it, or should not be picked.\n")
    ans = model.with_structured_output(Appraisal).invoke(prompt)
    ids = {c["id"]: c for c in cands}
    picks = [p for p in ans.picks if p.id in ids]
    w = sum(max(p.weight, 0) for p in picks) or 1
    level = sum(ids[p.id]["adjusted_usd_m2"] * (1 + p.adjustment_pct / 100) * max(p.weight, 0) for p in picks) / w
    bank_factor = E.APPRAISAL_FACTOR * (E.BANK_FIRST_FLOOR if s.floor == 1 else 1.0)
    used_all = sorted(c["adjusted_usd_m2"] for c in res["comparables"] if not c["outlier"])
    pos = min(max(ans.position_pct, 0), 100) / 100
    at = used_all[min(int(pos * (len(used_all) - 1) + 0.5), len(used_all) - 1)]
    street = res["asking_level_usd_m2"] / res["neighbourhood_level_usd_m2"]
    return {"key": row["key"], "level": level, "model_usd_m2": ans.usd_m2, "estimate": round(level * s.area * bank_factor, -3),
            "position_pct": ans.position_pct, "position_estimate": round(at * street * s.area * bank_factor, -3),
            "current": res["bank_appraisal"], "neighbourhood_level": res["neighbourhood_level_usd_m2"],
            "street_factor": (res["street_level"] or {}).get("factor"),
            "picks": [p.model_dump() for p in picks], "reasoning": ans.reasoning}


# --- With photos (--photos): the flat's own photos and each candidate's first photos, side by side. Candidates come
# from a live search (the crawl keeps no photos), saved per flat in data/ai_appraiser/search/<key>.json.
PHOTO_CANDIDATES = 12
PHOTOS_EACH = 3
SUBJECT_PHOTOS = 8


def live_listings(row):
    from apartment_estimator import tools
    path = OUT / "search" / f"{row['key']}.json"
    if path.exists():
        return json.loads(path.read_text())
    s = row["subject"]
    found = tools.client().search(row["urban"], s["area"] * 0.7, s["area"] * 1.3)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(found, ensure_ascii=False))
    return found


def appraise_with_photos(row, model):
    from apartment_estimator import photos, tools
    s = E.Subject(**row["subject"], exclude_ids=set(row["exclude"]))
    listings = live_listings(row)
    tools.label_first_floors(listings)
    res = E.estimate(listings, s)
    if not res.get("ok"):
        return None
    by_id = {x["id"]: x for x in listings}
    used = {c["id"]: c for c in res["comparables"] if not c["outlier"]}
    pool = [x for x in sorted((by_id[i] for i in used), key=lambda x: rank(s, x)) if x.get("images")][:PHOTO_CANDIDATES]
    content = [{"type": "text", "text": PROMPT.split("CANDIDATE COMPARABLES")[0].format(flat=flat_text(row["key"], row["subject"]))
                + "\nThe flat's photos follow, then each candidate's facts and first photos."}]
    from blind_test import subject_photos
    own = [photos._try(photos._download, u if not str(u).startswith("http") else photos.thumbnail(u))
           for u in subject_photos(BLIND[row["key"]])[:SUBJECT_PHOTOS]]
    content += [{"type": "image_url", "image_url": {"url": i}} for i in own if i]
    cands = {}
    for x in pool:
        c = used[x["id"]]
        lv = LEVELS.get(str(x["id"])) or {}
        facts = {"id": x["id"], "address": x.get("address"), "same_street": bool(s.street_id) and x.get("street_id") == s.street_id,
                 "area_m2": x["area"], "floor": f"{x.get('floor')}/{x.get('total_floors')}", "rooms": x.get("room"),
                 "condition": c["condition"], "text": E.text_of(x)[:400], "ask_usd_m2": c["ask_usd_m2"],
                 "adjusted_usd_m2": c["adjusted_usd_m2"]}
        cands[x["id"]] = facts
        content.append({"type": "text", "text": "CANDIDATE " + json.dumps(facts, ensure_ascii=False)})
        urls = [i.get("large") for i in x["images"] if isinstance(i, dict) and i.get("large")][:PHOTOS_EACH]
        imgs = [photos._try(photos._download, photos.thumbnail(u)) for u in urls]
        content += [{"type": "image_url", "image_url": {"url": i}} for i in imgs if i]
    ans = model.with_structured_output(Appraisal).invoke([{"role": "user", "content": content}])
    picks = [p for p in ans.picks if p.id in cands]
    w = sum(max(p.weight, 0) for p in picks) or 1
    level = sum(cands[p.id]["adjusted_usd_m2"] * (1 + p.adjustment_pct / 100) * max(p.weight, 0) for p in picks) / w
    bank_factor = E.APPRAISAL_FACTOR * (E.BANK_FIRST_FLOOR if s.floor == 1 else 1.0)
    return {"key": row["key"], "level": level, "model_usd_m2": ans.usd_m2, "estimate": round(level * s.area * bank_factor, -3),
            "current": res["bank_appraisal"], "neighbourhood_level": res["neighbourhood_level_usd_m2"],
            "candidates": len(cands), "picks": [p.model_dump() for p in picks], "reasoning": ans.reasoning}


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--run", default="2026-12-11_1444")
    ap.add_argument("--only", nargs="*")
    ap.add_argument("--workers", type=int, default=8)
    ap.add_argument("--model")
    ap.add_argument("--temperature", type=float, default=0)
    ap.add_argument("--tag", default="", help="saved as data/ai_appraiser/<run><tag>.json")
    ap.add_argument("--photos", action="store_true", help="the flat's and the candidates' photos (live search)")
    ap.add_argument("--research", action="store_true", help="add the run's research findings to the flat")
    ap.add_argument("--street-class", action="store_true", help="label candidates by the same-class streets")
    a = ap.parse_args()
    STREET_CLASS = a.street_class
    rows = [r for r in P.rows(a.run, eras={}) if not a.only or r["key"] in a.only]
    if a.research:
        for line in open(P.RESULTS / f"{a.run}.jsonl"):
            r = json.loads(line)
            found = P.lit(r.get("found"))
            if isinstance(found, list):
                FOUND[r["key"]] = [str(x) for x in found if "price" not in str(x).lower() and "$" not in str(x)]
    model = get_model(name=a.model, timeout=240, temperature=a.temperature)
    OUT.mkdir(exist_ok=True)
    path = OUT / f"{a.run}{a.tag}.json"
    saved = json.loads(path.read_text()) if path.exists() else {}
    lock = threading.Lock()

    def one(row):
        try:
            out = (appraise_with_photos if a.photos else appraise)(row, model)
        except Exception as e:
            print(row["key"], "failed:", type(e).__name__, str(e)[:200])
            return
        if out:
            with lock:
                saved[row["key"]] = out
                path.write_text(json.dumps(saved, ensure_ascii=False, indent=1))

    with ThreadPoolExecutor(a.workers) as pool:
        list(pool.map(one, rows))
    bank = {r["key"]: r["bank"] for r in rows}
    keys = [k for k in bank if k in saved]
    cur = [(saved[k]["current"] / bank[k] - 1) * 100 for k in keys]
    ai = [(saved[k]["estimate"] / bank[k] - 1) * 100 for k in keys]
    blend = [((saved[k]["estimate"] + saved[k]["current"]) / 2 / bank[k] - 1) * 100 for k in keys]
    print("current:", P.score(cur))
    print("AI     :", P.score(ai))
    print("blend  :", P.score(blend))

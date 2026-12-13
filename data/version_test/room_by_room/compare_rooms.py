"""Renovation judged side by side (the user, 13 Dec 2026): each worked-on flat's photos next to a comparable's, the same
room with the same room, better / same / worse, instead of one label for each flat. A test: nothing in the program
uses it. Only the 112 worked-on flats, never the set-aside ones; frames (nothing to compare) are skipped.

    .venv/bin/python data/version_test/room_by_room/compare_rooms.py --only apt_077 apt_010 --swap   # a pilot, each pair asked both ways round
    .venv/bin/python data/version_test/room_by_room/compare_rooms.py                                 # all; answers already saved are kept
    .venv/bin/python data/version_test/room_by_room/score.py                  # prices with and without it

The model sees "apartment A" and "apartment B" in a random order: it does not know which is ours, any price, any
label or any address. Answers: data/version_test/room_by_room/answers.json, {flat: {listing id: {...}}}, with
"better" = how much better the COMPARABLE is than our flat (-2 much worse ... +2 much better).
"""
import argparse
import base64
import glob
import io
import json
import random
import sys
import threading
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from typing import Literal

import httpx
from PIL import Image
from pydantic import BaseModel, Field

ROOT = Path(__file__).resolve().parents[3]
sys.path[:0] = [str(ROOT / "src"), str(ROOT / "data" / "version_test" / "three_tests")]
from langsmith import tracing_context  # noqa: E402

from apartment_estimator import photos  # noqa: E402
from apartment_estimator.model import get_model  # noqa: E402

OUT = ROOT / "data" / "version_test" / "room_by_room"
ANSWERS = OUT / "answers.json"
FINISHED = {"modern", "standard", "premium", "old_livable", "new", "old"}
EACH = 10      # comparables per flat
PICTURES = 8   # photos per flat in a pair
WIDTH = 770    # both sides at the size of myhome's small copies, so the size does not tell which flat is ours

STEP = {"B much worse": -2, "B worse": -1, "same": 0, "B better": 1, "B much better": 2}
Verdict = Literal["B much worse", "B worse", "same", "B better", "B much better"]
Room = Literal["B much worse", "B worse", "same", "B better", "B much better", "not shown in both"]

PROMPT = """Two apartments for sale in the same part of Tbilisi. First all photos of apartment A, then all photos of
apartment B. Compare their RENOVATION the way a buyer who visits both on the same day would, room against the same room:
A's kitchen with B's kitchen, A's bathroom with B's bathroom, A's rooms with B's rooms.

Judge what stays with the flat: floors, walls, ceilings, doors, windows, tiles, plumbing, kitchen units; how good the
materials and the workmanship are, how worn and how dated they look. Give furniture and appliances their own answer.
Do not judge: size, view, daylight, the building, tidiness, or how well the photos are taken. Expensive-looking is not
the same as well made: heavy curtains, glossy ceilings and ornaments do not make a renovation better.
Most pairs of renovated flats differ: say "same" only when a buyer would pay the same for either renovation.
Ignore any text, price or logo in the photos."""


class Comparison(BaseModel):
    kitchen: Room = Field(description="B's kitchen against A's kitchen: units, worktop, tiles, floor")
    bathroom: Room = Field(description="B's bathroom against A's bathroom: tiles, plumbing, shower or bath")
    rooms: Room = Field(description="B's living room and bedrooms against A's: floors, walls, ceilings, doors, windows")
    furniture: Room = Field(description="B's furniture and appliances against A's")
    why: str = Field(description="One sentence: the differences that decide it")
    overall: Verdict = Field(description="B's renovation as a whole against A's, without the furniture")
    sure: Literal["high", "medium", "low"] = Field(description="How well the photos show both renovations")


_pictures, _lock, _web = {}, threading.Lock(), httpx.Client(timeout=20, follow_redirects=True)


def picture(source):
    """A photo, at most WIDTH wide, as a JPEG data URL; None when it cannot be read."""
    if source not in _pictures:
        try:
            raw = (_web.get(source).raise_for_status().content if str(source).startswith("http")
                   else Path(source).read_bytes())
            im = Image.open(io.BytesIO(raw)).convert("RGB")
            im.thumbnail((WIDTH, WIDTH))
            b = io.BytesIO()
            im.save(b, "JPEG", quality=85)
            _pictures[source] = "data:image/jpeg;base64," + base64.b64encode(b.getvalue()).decode()
        except Exception:
            _pictures[source] = None
    return _pictures[source]


def spread(urls, n):
    """n photos spread over the whole listing (the first is always kept): the kitchen and bathroom come late."""
    if len(urls) <= n:
        return urls
    return [urls[round(i * (len(urls) - 1) / (n - 1))] for i in range(n)]


def saved_images():
    """listing id -> its photo links, from the saved searches and pages."""
    found = {}

    def walk(o):
        if isinstance(o, dict):
            if o.get("id") and isinstance(o.get("images"), list) and o["images"]:
                links = [i["large"] for i in o["images"] if isinstance(i, dict) and i.get("large")]
                try:
                    if len(links) > len(found.get(int(o["id"]), [])):
                        found[int(o["id"])] = links
                except (TypeError, ValueError):
                    pass
            for v in o.values():
                walk(v)
        elif isinstance(o, list):
            for v in o:
                walk(v)

    for path in glob.glob(str(ROOT / "data" / "myhome_cache" / "**" / "*.json"), recursive=True):
        try:
            walk(json.loads(Path(path).read_text()))
        except ValueError:
            pass
    return found


def pick(run, images):
    """The finished comparables to look at: the nearest in size, among those with enough photos."""
    ok = [c for c in run["comparable_list"] if not c["outlier"] and c["condition"] in ("new", "old")
          and len(images.get(int(c["id"]), [])) >= 5]
    return sorted(ok, key=lambda c: (abs(c["area"] / run["inputs"]["area"] - 1), int(c["id"])))[:EACH]


def compare(model, ours, theirs, flip):
    """(how much better the comparable is, the rooms, why). flip: the comparable is shown first."""
    a, b = (theirs, ours) if flip else (ours, theirs)
    content = [{"type": "text", "text": PROMPT}]
    for name, side in (("A", a), ("B", b)):
        content.append({"type": "text", "text": f"Photos of apartment {name}:"})
        content += [{"type": "image_url", "image_url": {"url": u}} for u in side]
    out = model.with_structured_output(Comparison, include_raw=True).invoke([{"role": "user", "content": content}])
    photos._count("compare", getattr(out["raw"], "usage_metadata", None) or {})
    got = out["parsed"]
    if not got:
        raise ValueError(str(out.get("parsing_error"))[:200])
    sign = -1 if flip else 1
    step = lambda v: None if v == "not shown in both" else sign * STEP[v]  # noqa: E731
    return {"better": step(got.overall), "kitchen": step(got.kitchen), "bathroom": step(got.bathroom),
            "rooms": step(got.rooms), "furniture": step(got.furniture), "sure": got.sure, "flip": flip, "why": got.why}


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--only", nargs="*")
    p.add_argument("--swap", action="store_true", help="ask every pair the other way round too (to a separate file)")
    a = p.parse_args()
    from common3 import now  # the latest saved result of each of the 112 (it refuses the set-aside flats)
    OUT.mkdir(parents=True, exist_ok=True)
    path = OUT / "answers_swapped.json" if a.swap else ANSWERS
    answers = json.loads(path.read_text()) if path.exists() else {}
    images, model = saved_images(), get_model(timeout=180, temperature=0)
    todo = []
    for run in now():
        key = run["key"]
        if (a.only and key not in a.only) or run["inputs"]["condition"] not in FINISHED:
            continue
        own = sorted(str(f) for f in (ROOT / "data" / "photos" / key).glob("*") if f.suffix in photos.IMAGE_TYPES)
        if len(own) < 3:
            print(key, "too few photos:", len(own))
            continue
        for c in pick(run, images):
            if str(c["id"]) not in answers.get(key, {}):
                todo.append((key, own, c))
    print(len(todo), "pairs to compare", flush=True)
    started, done, failed = time.time(), 0, []

    def work(job):
        nonlocal done
        key, own, c = job
        flip = random.Random(f"{key}-{c['id']}").random() < .5
        ours = [x for x in map(picture, spread(own, PICTURES)) if x]
        theirs = [x for x in map(picture, spread([photos.thumbnail(u) for u in images[int(c["id"])]], PICTURES)) if x]
        if len(theirs) < 3:
            failed.append((key, c["id"], "photos gone"))
            return
        for attempt in range(3):
            try:
                with tracing_context(enabled=False):
                    got = compare(model, ours, theirs, flip != a.swap)
                break
            except Exception as ex:
                if attempt == 2:
                    failed.append((key, c["id"], f"{type(ex).__name__} {ex}"[:160]))
                    return
                time.sleep(5 * (attempt + 1))
        with _lock:
            answers.setdefault(key, {})[str(c["id"])] = got
            done += 1
            if done % 50 == 0:
                path.write_text(json.dumps(answers, ensure_ascii=False, indent=1))
                print(done, "done", round(time.time() - started), "s", flush=True)

    with ThreadPoolExecutor(12) as pool:
        list(pool.map(work, todo))
    path.write_text(json.dumps(answers, ensure_ascii=False, indent=1))
    print("done", done, "failed", len(failed), failed[:4], "\nseconds", round(time.time() - started), photos.USAGE)


if __name__ == "__main__":
    main()

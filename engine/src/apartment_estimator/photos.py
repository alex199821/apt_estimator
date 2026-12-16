"""The apartment's renovation level, decided from its photos alone.

Listing text and the site's condition field are often wrong ("newly renovated" for a 13-year-old renovation,
"current renovation" when only walls and ceiling are left), so the level comes from what the photos show.
The model gets only the photos: no description, no site label, no price; the one exception is a line saying
the text calls some pictures renders (render_note).

The levels (asked for on 9 Dec 2026) go from 1, a ruined flat, to 6, premium, plus the frame stages of new
buildings. estimate.RENOVATION_USD_M2 says what each is worth.
"""
import base64
from concurrent.futures import ThreadPoolExecutor
from datetime import date
import json
import os
from pathlib import Path
import re
import threading
from typing import Literal

import httpx
from langsmith import tracing_context
from pydantic import BaseModel, Field

MAX_PHOTOS = 12  # listings put the best rooms first; 12 covers the flat without sending 30 pictures

# Renders mixed in with the real photos (16 Dec 2026): new_104's ad shows its bare-ceiling, kitchenless rooms and, beside
# them, computer pictures of how they could look; its text says "საილუსტრაციო რენდერები" (illustrative renders). The
# grader graded the pictures [4, 5, 5]: +18.6% against the bank; read as in progress +3.1%.
RENDERS = ("Some photos may be computer renders, visualisations or virtually staged rooms (perfect light, placed "
           "furniture and decor), often mixed in with real photos of a plainer or unfinished flat: they are not this "
           "apartment. Ignore them completely and judge only the real photographs. Developer renders and furniture "
           "catalogue pictures are not the apartment either.")
RENDER_WORDS = re.compile(r"რენდერ|ვიზუალიზაც|საილუსტრაციო|\brender|visuali[sz]|illustrative|рендер|визуализ", re.I)


def render_note(text):
    """A line for the photo readers when the ad's text says some of its pictures are renders, else ""."""
    return ("The seller's text says some of these pictures are renders or illustrations, not photos of the flat: "
            "judge only the real photographs." if text and RENDER_WORDS.search(text) else "")


def _with_note(prompt, note):
    return f"{prompt}\n\n{note}" if note else prompt


LEVELS = {
    "ruined": "1. Ruined: needs structural repair. Cracked or collapsing walls, damaged ceilings or roof, "
              "serious water damage, unsafe.",
    "needs_full_renovation": "2. Needs full renovation: worn out. Broken or rotten floors, peeling walls and "
                             "ceilings, very old wiring, plumbing and bathroom; not pleasant to live in as it is.",
    "old_livable": "3. Old but livable: an old (Soviet or 2000s) renovation, worn and dated: old parquet or "
                   "linoleum, wallpaper, old tiles and kitchen. You could move in, but it needs updating.",
    "standard": "4. Standard: an ordinary renovation, not modern, a bit dated or plain or 'ugly', but clean, "
                "in good order and fine to live in.",
    "modern": "5. Modern: a recent, modern renovation in good condition: even walls, new floors, modern "
              "kitchen and bathroom, nothing worn.",
    "premium": "6. Premium: a high-end or designer renovation: expensive materials, custom furniture and "
               "lighting, designer bathroom and kitchen.",
    # "Several rooms" (16 Dec 2026): new_128, done but for one bare ceiling and bulkhead over its living-kitchen, was
    # called in progress and lost its grades (-14.3% against the bank; graded 4: -1.4%).
    "in_progress": "Renovation in progress: clearly not finished in several rooms: bare plaster or screed, "
                   "unfinished walls or ceilings, tools and materials lying around.",
    "white_frame": "White or green frame (a new building): plastered walls and screed floors, no finished "
                   "floors, no kitchen, no finished bathroom; maybe windows, wiring and pipes.",
    "black_frame": "Black frame (a new building): bare concrete or brick, no plaster, no screed.",
    "unclear": "Unclear: the photos show no interior of this apartment (only the building, renders, plans or "
               "the view).",
}

PROMPT = ("These are the photos of one apartment for sale in Tbilisi. Decide its renovation level from the "
          "photos only. Choose exactly one:\n\n" + "\n".join(f"- {k}: {v}" for k, v in LEVELS.items()) + """

Judge the rooms, not the building, the entrance or the view. If rooms differ, go by the main rooms
(living room, kitchen, bedrooms) and the bathroom. Nearly finished counts as finished: if the floors, walls,
ceilings, doors and bathroom tiles are done and only light fittings, sanitary ware, kitchen cabinets, skirting or
furniture are missing, judge the finished renovation (standard or modern), not in_progress; so is a finished flat
with one unfinished ceiling or bulkhead. """ + "{renders}" + """ Between two levels, choose the lower one unless the
photos clearly show the higher.""").replace("{renders}", RENDERS)


# For comparables the question is what level the flat is being sold at: its asking price follows that, not a
# snapshot of the rooms. Tested on 9 Dec 2026: the room-state prompt (PROMPT) called nearly finished flats "in
# progress" and staged white-frame listings "white frame", which sellers price as finished; the site's own
# labels sorted prices better. This prompt starts from the seller's label and refines it.
COMPARABLE_PROMPT = ("These are the photos of one apartment for sale in Tbilisi. The seller lists it as: "
                     "{site_label}.\n\nDecide the renovation level the apartment is being sold at. Choose "
                     "exactly one:\n\n" + "\n".join(f"- {k}: {v}" for k, v in LEVELS.items()) + """

How to decide:
- Start from the seller's label. Change to another kind of level (finished vs. frame vs. in progress) only if
  the photos clearly contradict it in most rooms. A seller's "newly renovated" flat that is plainly a worn
  Soviet interior is old_livable; one with bare concrete everywhere is a frame.
- Within the seller's kind, use the photos to be precise: a finished flat is premium, modern, standard,
  old_livable, needs_full_renovation or ruined; a frame flat is white_frame or black_frame.
- Nearly finished counts as finished: if floors, walls, ceilings and the bathroom are done and only kitchen
  cabinets, light fittings, skirting or furniture are missing, judge the finished renovation (standard or
  modern), not in_progress.
- Construction clutter does not change the level: protective sheeting, dust, boxes or tools in an otherwise
  finished flat.
- Use in_progress only when large parts are clearly unfinished (bare walls or ceilings in several rooms).
- Developer renders, show flats and catalogue pictures are not this apartment: if they are all there is,
  answer unclear.""")


class Assessment(BaseModel):
    level: Literal[tuple(LEVELS)]
    confidence: Literal["high", "medium", "low"]
    interior_photos: int = Field(description="How many photos show the apartment's own interior")
    reason: str = Field(description="One short sentence: what in the photos decided it")
    description: str = Field(description="2-3 sentences describing the interior as the photos show it: floors, "
                                         "walls and ceilings, kitchen, bathroom, windows and doors, furniture, and "
                                         "how old the renovation looks")



# A first floor is priced by what kind it is (the user, 11 Dec 2026): in a Soviet block a minus, onto a dark Italian
# yard a big minus, with its own garden, terrace or yard neutral or even a plus. The listing text says some of it
# (scripts/measure_first_floor.py); the photos show what sellers leave out, darkness above all.
FIRST_FLOOR_PROMPT = ("These are the photos of one FIRST-FLOOR apartment for sale in Tbilisi. Look at every photo, "
                      "including the views out of the windows, the building and any yard, and answer from what the "
                      "photos show. Developer renders are not this apartment. Say unclear when the photos do not show it.")


class FirstFloorView(BaseModel):
    private_outdoor: Literal["yes", "no", "unclear"] = Field(
        description="Does the flat have its OWN garden, lawn, yard, patio or terrace that only it uses: a door from "
                    "the flat straight onto it, a fenced or walled private area? A shared building yard or an ordinary "
                    "balcony is no.")
    italian_yard: Literal["yes", "no", "unclear"] = Field(
        description="Is it a traditional Tbilisi Italian-yard building: an old house around a shared inner courtyard, "
                    "usually with wooden or iron galleries along it and shared outside stairs?")
    light: Literal["dark", "normal", "bright", "unclear"] = Field(
        description="Daylight in the main rooms: dark (little daylight, lamps on in daytime, windows onto a wall, a "
                    "narrow yard or a building close by, bars on the windows), normal, or bright")
    windows_face: Literal["street", "inner yard", "own garden or greenery", "wall or close building", "unclear"]
    # Signs of a low-quality ground floor (the user, 11 Dec 2026), measured in estimate.FIRST_FLOOR_KINDS
    window_size: Literal["small", "normal", "large", "unclear"] = Field(
        "unclear", description="the main rooms' windows, against a typical flat")
    window_bars: Literal["yes", "no", "unclear"] = Field("unclear", description="security bars or grilles on the windows")
    ceiling: Literal["low", "normal", "high", "unclear"] = "unclear"
    finish: Literal["low", "average", "high", "unclear"] = Field(
        "unclear", description="quality of the finishes and fittings, whatever their age: cheap and worn = low, neat "
                               "and ordinary = average, expensive materials and careful work = high")
    entrance: Literal["worn", "ordinary", "smart", "unclear"] = Field(
        "unclear", description="the building's entrance, stairs or common areas, if shown")
    evidence: str = Field(description="One or two sentences: what in the photos shows the above")


def assess_first_floor(photo_urls, model, max_photos=16):
    """What kind of first floor the photos show: a FirstFloorView, or None without photos."""
    with ThreadPoolExecutor(6) as pool:
        images = [x for x in pool.map(lambda u: _try(_download, u), list(photo_urls)[:max_photos]) if x]
    if not images:
        return None
    content = [{"type": "text", "text": FIRST_FLOOR_PROMPT}] + \
              [{"type": "image_url", "image_url": {"url": i}} for i in images]
    return model.with_structured_output(FirstFloorView).invoke([{"role": "user", "content": content}])


WINDOWS_PROMPT = ("These are the photos of one FIRST-FLOOR apartment for sale in Tbilisi, in a newer building. Go photo by "
                  "photo and look at each room's window. A small or high window is a short strip near the ceiling, or "
                  "one whose sill is at chest height or above, so you cannot look out normally; an ordinary window "
                  "starts at about waist height; a large one reaches close to the floor. Count rooms, not photos: the "
                  "same room can be shown twice. Ignore bathrooms, storerooms and the building's lobby.")


class Windows(BaseModel):
    rooms_small_or_high: int = Field(description="living rooms and bedrooms whose window is small or high")
    rooms_ordinary: int
    rooms_large: int
    evidence: str


def assess_windows(photo_urls, model, max_photos=14):
    """A first floor's windows room by room (Windows; see estimate.mostly_small_windows), or None without photos."""
    with ThreadPoolExecutor(6) as pool:
        images = [x for x in pool.map(lambda u: _try(_download, u), list(photo_urls)[:max_photos]) if x]
    if not images:
        return None
    content = [{"type": "text", "text": WINDOWS_PROMPT}] + [{"type": "image_url", "image_url": {"url": i}} for i in images]
    return model.with_structured_output(Windows).invoke([{"role": "user", "content": content}])


IMAGE_TYPES = {".webp": "image/webp", ".jpg": "image/jpeg", ".jpeg": "image/jpeg", ".png": "image/png"}


def _download(url):
    """A photo as a data URL, from the web or from a saved file (data/photos, see scripts/download_photos.py)."""
    if not str(url).startswith(("http://", "https://")):
        path = Path(url)
        return f"data:{IMAGE_TYPES.get(path.suffix.lower(), 'image/jpeg')};base64,{base64.b64encode(path.read_bytes()).decode()}"
    r = httpx.get(url, timeout=20, follow_redirects=True)
    r.raise_for_status()
    kind = r.headers.get("content-type", "image/jpeg").split(";")[0]
    return f"data:{kind};base64,{base64.b64encode(r.content).decode()}"


def _try(f, x):
    try:
        return f(x)
    except Exception:
        return None


def thumbnail(url):
    """myhome.ge's smaller copy of a photo (770 px wide instead of 1748): a third of the bytes and tokens."""
    if "tnet.ge" in url and url.endswith(".webp") and not url.endswith("_thumb.webp"):
        return url[:-5] + "_thumb.webp"
    return url


def assess_condition(photo_urls, model, max_photos=MAX_PHOTOS, small=False, prompt=None, note=""):
    """The renovation level from the photos: an Assessment, or None without photos.
    small: use myhome.ge's thumbnails (cheaper; used for comparables). prompt: instead of PROMPT. note: a line added
    to it (render_note)."""
    urls = [thumbnail(u) if small else u for u in list(photo_urls)[:max_photos]]
    with ThreadPoolExecutor(6) as pool:
        images = [x for x in pool.map(lambda u: _try(_download, u), urls) if x]
    if not images:
        return None
    content = [{"type": "text", "text": _with_note(prompt or PROMPT, note)}] + \
              [{"type": "image_url", "image_url": {"url": i}} for i in images]
    out = model.with_structured_output(Assessment, include_raw=True).invoke([{"role": "user", "content": content}])
    _count(getattr(model, "model", None) or getattr(model, "model_name", "?"),
           getattr(out["raw"], "usage_metadata", None) or {})
    if out.get("parsing_error") or not out.get("parsed"):
        raise ValueError(f"unreadable answer: {out.get('parsing_error')}")
    return out["parsed"]


# The building's era and class (11 Dec 2026, moved here from scripts/photo_era.py). myhome's "new building" covers
# everything from the 1990s to today. Measured on 590 market listings (scripts/measure_building_class.py), against
# the same neighbourhood, condition and size band: 2000-2012 -8.5% (50; 95% -13 to -4), with economy class -12%
# (18), other classes -7% (32); 2013-2019 and 2020+ about 0; economy class built later -6% (51). The test flats
# judged 2000-2012 were priced +4.6% too high (11 flats; apt_077 +42%, apt_026 +16%).
ERAS = ["before 2000", "2000-2012", "2013-2019", "2020 or later", "unclear"]
ERA_PROMPT = ("These are the photos of one apartment for sale in Tbilisi, in a building the site calls 'new' (built "
              "after the Soviet era). Judge the BUILDING, not the flat's renovation: when was it built and what class "
              "is it? Use the facade, windows, balconies, entrance, staircase, lift, and the views out of the windows. "
              "Say unclear when the photos do not show enough. Ignore any text, prices or documents in the photos.")


class Era(BaseModel):
    era: Literal[tuple(ERAS)] = Field(
        description="When the BUILDING was built, judged from the building itself: facade, windows and frames, "
                    "balcony railings, entrance, staircase and lift, gas pipes or meters on the facade, the "
                    "neighbouring buildings seen from the windows. Not from the flat's renovation.")
    building_class: Literal["economy", "comfort", "business", "premium", "unclear"] = Field(
        description="The building's class: economy (plain block, basic shared spaces), comfort (ordinary modern "
                    "building), business (quality facade, lobby, landscaped yard), premium (high-end materials, "
                    "concierge, designed lobby)")
    building_shown: bool = Field(description="Whether any photo shows the building's exterior, entrance or staircase")
    evidence: str = Field(description="One or two sentences: what in the photos shows the era and class")


def assess_era(photo_urls, model, max_photos=40, small=True):
    """The building's era and class from the photos (an Era), or None without photos. small: thumbnails."""
    urls = [thumbnail(u) if small else u for u in list(photo_urls)[:max_photos]]
    with ThreadPoolExecutor(8) as pool:
        images = [x for x in pool.map(lambda u: _try(_download, u), urls) if x]
    if not images:
        return None
    content = [{"type": "text", "text": ERA_PROMPT}] + [{"type": "image_url", "image_url": {"url": i}} for i in images]
    out = model.with_structured_output(Era, include_raw=True).invoke([{"role": "user", "content": content}])
    _count(getattr(model, "model", None) or getattr(model, "model_name", "?"),
           getattr(out["raw"], "usage_metadata", None) or {})
    if out.get("parsing_error") or not out.get("parsed"):
        raise ValueError(f"unreadable answer: {out.get('parsing_error')}")
    return out["parsed"]


# Photo checks in this run by model: calls and tokens, so a run can report what it cost
USAGE = {}
_usage_lock = threading.Lock()


def _count(model_name, usage):
    with _usage_lock:
        u = USAGE.setdefault(str(model_name).split("/")[-1], {"calls": 0, "input_tokens": 0, "output_tokens": 0})
        u["calls"] += 1
        u["input_tokens"] += usage.get("input_tokens", 0)
        u["output_tokens"] += usage.get("output_tokens", 0)


# Comparables (off by default, see tools.CHECK_COMPARABLE_PHOTOS): a cheaper model (Flash Lite) writes each
# comparable's description and level from its photos,
# on myhome.ge's thumbnails, fewer photos, and a cache on disk so a listing is
# checked once (comparables repeat between estimates). Checked on 9 Dec 2026 on the 73 blind apartments:
# Flash Lite on 8 thumbnails gave the same level as Flash on 12 full photos for 84%, within one step for 96%.
COMPARABLE_MODEL = "google_genai:gemini-3.5-flash-lite"
COMPARABLE_PHOTOS = 8
CACHE = Path(__file__).resolve().parents[2] / "data" / "photo_levels.json"
# The test apartments' own levels, by blind key (scripts/blind_test.py): decided once from the saved photos and
# reused, so an apartment's estimate no longer moves between runs because the model saw its photos differently
# (6 of 68 levels flipped between two runs on 9-10 Dec 2026).
SUBJECT_CACHE = CACHE.with_name("photo_levels_subjects.json")
PARALLEL_CHECKS = threading.Semaphore(16)  # photo checks in flight at once, for the whole program


class LevelCache:
    """key -> {"level", "confidence", "reason", "description", "model", "checked"}, in a JSON file: listing ids
    in data/photo_levels.json (comparables), blind keys in data/photo_levels_subjects.json (test apartments)."""

    def __init__(self, path=CACHE):
        self.path, self.lock = path, threading.Lock()
        self.data = json.loads(path.read_text()) if path.exists() else {}

    def get(self, listing_id):
        return self.data.get(str(listing_id))

    def put(self, listing_id, assessment, model_name):
        with self.lock:
            self.data[str(listing_id)] = {"level": assessment.level, "confidence": assessment.confidence,
                                          "reason": assessment.reason, "description": assessment.description,
                                          "model": model_name.split(":")[-1], "checked": date.today().isoformat()}

    def save(self):
        with self.lock:
            tmp = self.path.with_name(f"{self.path.name}.{os.getpid()}.{threading.get_ident()}.tmp")  # one per save
            tmp.write_text(json.dumps(self.data, ensure_ascii=False, indent=0))
            tmp.replace(self.path)


def label_comparables(listings, model, cache):
    """Set listing["photo_level"] on each listing from its photos (cache first). Returns how many were
    newly checked. A listing whose photos cannot be read keeps its site label."""
    todo = [x for x in listings if not cache.get(x["id"])]

    def check(listing):
        urls = [i.get("large") for i in listing.get("images") or [] if isinstance(i, dict) and i.get("large")]
        # Not traced: thousands of calls with 8 photos each overwhelm LangSmith (14 MB uploads failed on
        # 9 Dec 2026). The result is kept in the cache and in the estimate's comparables table instead.
        with PARALLEL_CHECKS, tracing_context(enabled=False):
            try:
                seen = assess_condition(urls, model, max_photos=COMPARABLE_PHOTOS, small=True)
            except Exception:
                return 0
        if seen:
            cache.put(listing["id"], seen, COMPARABLE_MODEL)
            return 1
        return 0

    with ThreadPoolExecutor(8) as pool:
        checked = sum(pool.map(check, todo))
    if checked:
        cache.save()
    for x in listings:
        hit = cache.get(x["id"])
        if hit:
            x["photo_description"] = hit.get("description")
            if hit["level"] != "unclear":
                x["photo_level"] = hit["level"]
    return checked


# Building eras: the flat's own (majority of three checks on its photos and its reposts' photos: one check called
# apt_077 "2013-2019" once and "2000-2012" six times) and its comparables' (one cheap check on thumbnails, only for
# flats in older buildings, cached by listing ID in data/photo_eras.json).
ERA_CACHE = CACHE.with_name("photo_eras.json")
ERA_VOTES = 3


def subject_era(photo_urls, model, votes=ERA_VOTES):
    """{"era", "building_class", "building_shown", "evidence", "votes"}: the majority of `votes` checks on full-size
    photos (on thumbnails the gas meters and railings that date apt_077 are lost: it came out "2013-2019"), or None."""
    from collections import Counter
    import contextvars
    # Each check runs in the caller's context, so in a traced run the votes are part of the flat's trace instead of
    # three traces of their own (a thread does not inherit the context by itself)
    contexts = [contextvars.copy_context() for _ in range(votes)]
    with ThreadPoolExecutor(votes) as pool:
        seen = [x for x in pool.map(lambda ctx: ctx.run(_try, lambda u: assess_era(u, model, small=False), photo_urls),
                                    contexts) if x]
    if not seen:
        return None
    era = Counter(x.era for x in seen).most_common(1)[0][0]
    same = [x for x in seen if x.era == era]
    cls = Counter(x.building_class for x in same).most_common(1)[0][0]
    pick = next(x for x in same if x.building_class == cls)
    return {"era": era, "building_class": cls, "building_shown": any(x.building_shown for x in same),
            "evidence": pick.evidence, "votes": [f"{x.era}/{x.building_class}" for x in seen]}


# A poor-quality new building (the user, 12 Dec 2026): "if a new building is bad it can cost as much as Soviet
# Chekhuri projects - we could figure that out only with building photos"; "the pricing should be between Soviet and
# good proper new buildings; this type was built mostly pre 2016, mostly 2000-2012". apt_077 (+45%, Bagebi, Tskneti
# Highway) is one: mismatched colours and balconies on the block opposite, and its own wall looks the same. The era
# check calls it an ordinary 2013-2019 comfort building. Such a flat is priced halfway to old buildings
# (tools.poor_build_factor). Only a majority of three checks on full-size photos counts.
BUILD_PROMPT = ("These are the photos of one apartment for sale in Tbilisi, in a building the site calls 'new' (built "
                "after the Soviet era). Judge the BUILDING's construction quality, not the flat's renovation. Many "
                "buildings put up cheaply, mostly in 2000-2012 and almost none after 2016, sell well below proper new "
                "buildings. A photo taken from the flat's own balcony or window along a wall that runs beside it (with "
                "the flat's own railing, gas meter, window or satellite dish in view) shows this building's facade: "
                "count it. When that wall stands next to another block that looks the same (the same plaster, pipes, "
                "window bars or railings), the two are the same type of building, often one complex: judge the building "
                "from that block's facade as well. A neighbouring block that looks different says nothing about this "
                "building. Answer poor only when the photos show the building's exterior, entrance or staircase and "
                "they show at least two of: balconies and windows that differ from flat to flat because each owner "
                "glazed, enclosed, painted or barred their own; bare concrete, patchy, stained or crumbling plaster, or "
                "a facade never finished; a bare or unfinished concrete staircase or entrance with no lobby; makeshift "
                "additions or rusty welded railings. A plain but finished and uniform facade is ordinary, not poor, "
                "and so is a building that looks built after 2016. When unsure, answer ordinary. Ignore any text, "
                "prices or documents in the photos.")


class BuildQuality(BaseModel):
    quality: Literal["poor", "ordinary_or_better", "not_shown"] = Field(
        description="poor: a cheaply built post-Soviet building (see the signs); ordinary_or_better: any other "
                    "building; not_shown: no photo shows the building's exterior, entrance or staircase")
    evidence: str = Field(description="One or two sentences: what in the photos shows it")


def assess_build_quality(photo_urls, model, max_photos=40):
    """The building's construction quality from full-size photos (a BuildQuality), or None without photos."""
    urls = list(photo_urls)[:max_photos]
    with ThreadPoolExecutor(8) as pool:
        images = [x for x in pool.map(lambda u: _try(_download, u), urls) if x]
    if not images:
        return None
    content = [{"type": "text", "text": BUILD_PROMPT}] + [{"type": "image_url", "image_url": {"url": i}} for i in images]
    out = model.with_structured_output(BuildQuality, include_raw=True).invoke([{"role": "user", "content": content}])
    _count(getattr(model, "model", None) or getattr(model, "model_name", "?"),
           getattr(out["raw"], "usage_metadata", None) or {})
    if out.get("parsing_error") or not out.get("parsed"):
        raise ValueError(f"unreadable answer: {out.get('parsing_error')}")
    return out["parsed"]


def subject_build_quality(photo_urls, model, votes=ERA_VOTES):
    """{"poor": bool, "votes", "evidence"}: poor only when most of `votes` checks say so, or None."""
    import contextvars
    contexts = [contextvars.copy_context() for _ in range(votes)]
    with ThreadPoolExecutor(votes) as pool:
        seen = [x for x in pool.map(lambda ctx: ctx.run(_try, lambda u: assess_build_quality(u, model), photo_urls),
                                    contexts) if x]
    if not seen:
        return None
    poor = [x for x in seen if x.quality == "poor"]
    pick = poor[0] if len(poor) * 2 > votes else next((x for x in seen if x.quality != "poor"), seen[0])
    return {"poor": len(poor) * 2 > votes, "votes": [x.quality for x in seen], "evidence": pick.evidence}


# A second AI as photo inspector (the user, 13 Dec 2026): "modern" covers both a good renovation and a low-cost builder
# finish. Another model than the program's looks at the photos only, without our label, the text or a price. A flat we
# call modern is priced as standard when most of three looks see a CHEAP finish; one look names other flats than the
# next, hence the three. Something missing (a kitchen, sanitary ware, skirting, a loose wire) does not lower a flat:
# nearly finished counts as finished. Until 14 Dec 2026 a cheap or ORDINARY finish with something unfinished lowered it;
# that marked finished flats as unfinished, and the user decided to grade flats as they are, also at a cost in accuracy.
# The inspector's own level did not help (4 closer, 8 farther), nor did letting the two AIs discuss it.
INSPECTOR_MODEL = "google_genai:gemini-3.1-pro-preview"
INSPECTOR_PHOTOS = 14  # spread over the whole listing
INSPECTOR_SIZE = 770
FINISH_VOTES = 3
INSPECT_PROMPT = """You are a property inspector for a bank in Tbilisi. These are the photos of one flat, numbered from 1 in the order shown. Report only what can be
seen. Look closely at floors and skirting, wall and ceiling edges, doors, windows, the kitchen units, tiles and plumbing. Tidy furniture, bright lamps
and edited light are not quality; a lived-in mess is not a defect. Then choose its renovation level, exactly one:
""" + "\n".join(f"- {k}: {v}" for k, v in LEVELS.items())


class Inspection(BaseModel):
    findings: list[str] = Field(description="Up to 6 short findings, each with the photo number it is seen in: "
                                            "materials, workmanship, age, wear, anything missing")
    finish: Literal["cheap", "ordinary", "good", "high-end", "frame", "not shown"] = Field(
        description="Materials and workmanship, whatever the age. cheap = low-cost builder finish")
    unfinished: Literal["yes", "no", "not shown"] = Field(
        description="In a renovated flat: no kitchen, a gap where an appliance belongs, loose wires, exposed pipes or "
                    "boiler hoses, raw edges")
    age_of_renovation: Literal["under 3 years", "3-8 years", "over 8 years", "cannot tell"]
    level: Literal[tuple(LEVELS)]


def _smaller(url):
    """A photo as a data URL, at most INSPECTOR_SIZE pixels on its longer side."""
    import io
    from PIL import Image
    data = base64.b64decode(_download(url).split(",", 1)[1])
    im = Image.open(io.BytesIO(data)).convert("RGB")
    im.thumbnail((INSPECTOR_SIZE, INSPECTOR_SIZE))
    out = io.BytesIO()
    im.save(out, "JPEG", quality=85)
    return f"data:image/jpeg;base64,{base64.b64encode(out.getvalue()).decode()}"


def inspect_finish(photo_urls, model):
    """One look of the photo inspector (an Inspection), or None without photos."""
    urls = list(photo_urls)
    if len(urls) > INSPECTOR_PHOTOS:
        urls = [urls[round(i * (len(urls) - 1) / (INSPECTOR_PHOTOS - 1))] for i in range(INSPECTOR_PHOTOS)]
    with ThreadPoolExecutor(6) as pool:
        images = [x for x in pool.map(lambda u: _try(_smaller, u), urls) if x]
    if not images:
        return None
    content = [{"type": "text", "text": INSPECT_PROMPT}] + [{"type": "image_url", "image_url": {"url": i}} for i in images]
    out = model.with_structured_output(Inspection, include_raw=True).invoke([{"role": "user", "content": content}])
    _count(getattr(model, "model", None) or getattr(model, "model_name", "?"),
           getattr(out["raw"], "usage_metadata", None) or {})
    if out.get("parsing_error") or not out.get("parsed"):
        raise ValueError(f"unreadable answer: {out.get('parsing_error')}")
    return out["parsed"]


def subject_finish(photo_urls, model, votes=FINISH_VOTES):
    """{"basic": bool, "votes", "findings"}: basic when most of `votes` looks see a cheap finish (low_cost_finish).
    None when fewer than two looks could be read: the flat then keeps its level."""
    import contextvars
    contexts = [contextvars.copy_context() for _ in range(votes)]
    with ThreadPoolExecutor(votes) as pool:
        seen = [x for x in pool.map(lambda ctx: ctx.run(_try, lambda u: inspect_finish(u, model), photo_urls),
                                    contexts) if x]
    if len(seen) * 2 <= votes:
        return None
    hits = [x for x in seen if x.finish == "cheap"]
    basic = len(hits) * 2 > votes
    pick = hits[0] if basic else next((x for x in seen if x not in hits), seen[0])
    return {"basic": basic, "votes": [f"{x.finish}/{'unfinished' if x.unfinished == 'yes' else 'complete'}" for x in seen],
            "findings": pick.findings}


LOW_COST_REASON = "looks modern, but the materials and workmanship are low-cost"


def low_cost_finish(finish):
    """Most looks call the finish cheap. Read from the votes, so answers saved under the older rule count right too."""
    return bool(finish) and sum(v.startswith("cheap") for v in finish["votes"]) * 2 > FINISH_VOTES


def inspected_level(level, finish):
    """The level to price at: a modern flat with a low-cost finish is standard. Missing parts do not count."""
    return "standard" if level == "modern" and low_cost_finish(finish) else level


# Where a finished flat stands within its renovation level (the user, 13 Dec 2026: an AI evaluator for every flat). It
# sees the photos, our level and our reason, lists the weak and the strong signs, and says whether the flat is at the
# weak end, in the middle or at the strong end of the level. When 3 of 4 looks name the same end, the flat is priced
# half a step that way (estimate.subject_renovation). Gemini Flash Lite with medium thinking did as well as Pro
# (offline on the 112: 6.13 and 6.13 on two sets of looks, Pro 6.07, without it 6.27) and is about four times faster.
# Changing the whole level on its verdict did not help, nor did asking this inside assess_condition.
# Full run on the 112 (2026-12-13_2345), its own effect with and without it: mean miss 6.43 -> 6.32, within 5 / 10% the
# same 56 / 89 (5 flats moved: 4 closer, 1 farther). A small gain, mostly from flats we price too low.
PLACE_MODEL = "google_genai:gemini-3.5-flash-lite"
PLACE_THINKING = "medium"
PLACE_VOTES = 4
PLACE_NEED = 3
PLACE_LEVELS = ("premium", "modern", "standard", "old_livable", "needs_full_renovation")
PLACE_PROMPT = """You check the work of an appraiser at a bank in Tbilisi. These are the photos of one flat. The levels, from best to worst:
""" + "\n".join(f"- {k}: {LEVELS[k]}" for k in PLACE_LEVELS) + """

Our appraiser wrote: {level}. Reason: {why}

Look for yourself, room by room: floors and skirting, wall and ceiling edges, doors, windows, kitchen units, tiles, plumbing, radiators, and how old the finishes look. Good light, editing, tidy furniture and decoration are not quality; clutter is not a defect.
Nearly finished counts as finished: when floors, walls, ceilings, doors and tiles are done, missing light fittings, sanitary ware, kitchen units, skirting or furniture are not a weak sign.
List the weak signs and the strong signs first, then decide. Our appraiser is usually right, and errors go both ways: say "too generous" or "too strict" only when the photos clearly show another level."""


class Place(BaseModel):
    weak_signs: list[str] = Field(description="Up to 5 things that speak for a LOWER level: cheap materials, age, "
                                              "wear, poor workmanship, dated taste")
    strong_signs: list[str] = Field(description="Up to 5 things that speak for a HIGHER level")
    verdict: Literal["too generous", "right", "too strict"] = Field(
        description="Our level against what a careful bank appraiser would write down")
    place_in_level: Literal["weak end", "middle", "strong end"] = Field(
        description="Against other Tbilisi flats of the level YOU think is right")
    level: Literal[PLACE_LEVELS]
    reason: str = Field(description="At most 25 words")


def _spread_photos(photo_urls):
    """Up to INSPECTOR_PHOTOS photos spread over the whole listing, made smaller, as data URLs."""
    urls = list(photo_urls)
    if len(urls) > INSPECTOR_PHOTOS:
        urls = [urls[round(i * (len(urls) - 1) / (INSPECTOR_PHOTOS - 1))] for i in range(INSPECTOR_PHOTOS)]
    with ThreadPoolExecutor(6) as pool:
        return [x for x in pool.map(lambda u: _try(_smaller, u), urls) if x]


def subject_place(photo_urls, level, why, model, votes=PLACE_VOTES):
    """{"place": "weak end", "strong end" or None, "votes", "reason"} for a finished flat: the end that PLACE_NEED of
    the looks name. None when the level is not a finished one or too few looks could be read."""
    import contextvars
    if level not in PLACE_LEVELS:
        return None
    images = _spread_photos(photo_urls)
    if not images:
        return None
    text = PLACE_PROMPT.format(level=level, why=why or "not given")

    def look(n):
        shown = images[::-1] if n % 2 else images  # every second look sees the photos in the other order
        content = [{"type": "text", "text": text}] + [{"type": "image_url", "image_url": {"url": i}} for i in shown]
        out = model.with_structured_output(Place, include_raw=True).invoke([{"role": "user", "content": content}])
        _count(getattr(model, "model", None) or getattr(model, "model_name", "?"),
               getattr(out["raw"], "usage_metadata", None) or {})
        return out["parsed"]
    contexts = [contextvars.copy_context() for _ in range(votes)]
    with ThreadPoolExecutor(votes) as pool:
        seen = [x for x in pool.map(lambda n: contexts[n].run(_try, look, n), range(votes)) if x]
    if len(seen) < PLACE_NEED:
        return None
    named = [x.place_in_level for x in seen]
    place = next((p for p, other in (("weak end", "strong end"), ("strong end", "weak end"))
                  if named.count(p) >= PLACE_NEED and other not in named), None)
    return {"place": place, "votes": named,
            "reason": next((x.reason for x in seen if x.place_in_level == place), seen[0].reason)}


# The user's renovation categories (14-15 Dec 2026), for the flat being priced only. They replace the place in the level
# above (estimate.USE_CATEGORIES off = the old way). Three looks by Gemini Flash Lite, photos only, the second with the
# photos turned round; each is priced by estimate.CATEGORY_USD_M2 and the mean counts. No age of the renovation anywhere:
# an old one can be beautiful. Saved results, within 5% / mean miss against the levels before: 81 locked flats 25 -> 31,
# 12.2 -> 12.1%; 143 worked-on 63 -> 63, 7.5 -> 7.6%. So not a proven gain in price; kept because the grades are right.
# Grading the comparables the same way (2,814 ads) brought nothing.
CATEGORY_MODEL = "google_genai:gemini-3.5-flash-lite"
CATEGORY_THINKING = "medium"
CATEGORY_VOTES = 3
CATEGORY_NAMES = {6: 'wow', 5: 'good quality', 4: 'standard', 3: 'economy or bad taste', 2: 'old but livable', 1: 'unlivable', 0: 'structural damage'}
CATEGORIES = {
    6: 'Wow. Most visitors would say "wow" and remember it. ONE clear design idea runs through the whole flat: colours, ceilings, floors and doors were clearly planned together, or original features (high ceilings, mouldings, parquet, old doors) were restored and carefully set off in every room; or the materials are expensive and custom made throughout. A clean new renovation is not a wow.',
    5: 'Good quality. Renovated, looks good and well made as a whole, in a clean modern or a restored classic style, with a modern or well restored kitchen and bathroom, in good order. One small dated or cheap thing does not change that.',
    4: 'Standard. Renovated with ordinary materials, in good order and fine to live in as it is. It may have one or two dated or cheap things, or one fault such as a damp wall in an otherwise good flat.',
    3: 'Renovated, but with a problem all over the flat: an economy renovation (the cheapest materials, careless work), or bad taste (loud colours, gaudy tiles, heavy patterned wallpaper, showy ceilings in most rooms), or faults in several rooms. A buyer would want to redo much of it.',
    2: 'Old but livable. Not really renovated, or so long ago that it shows everywhere: old wallpaper, old tiles and plumbing, an old kitchen, old painted doors and windows, worn parquet or linoleum, a stain here or there. But it is whole and kept up: a buyer could live in it as it is for some years before renovating.',
    1: 'Unlivable, everything has to be redone. Floors, walls or ceilings, kitchen and bathroom have decayed, not just aged: peeling, stained, crumbling or cracked surfaces, broken or rotten floors, rusty or crude exposed pipes, loose wires, filthy or broken kitchen or bathroom. A buyer would renovate all of it BEFORE moving in. People may still be living in it, and one room may look better.',
    0: 'Serious structural damage. Collapsing or deeply cracked walls or ceilings, sagging floors, a failing roof. Hairline or plaster cracks are not this.',
}
CATEGORY_PROMPT = """These are the photos of one flat for sale in Tbilisi. Put it into one category. Be a strict appraiser, not a seller: sellers show the best side.

""" + "\n".join(f"{k}. {v}" for k, v in CATEGORIES.items()) + """

How to decide, in this order:
A. Has the flat been properly renovated? Look at the bathroom, the kitchen, the floors, the doors and the walls. If most of them are still the old ones or visibly worn, it is 2 or 1, however clean and tidy it is. Then count what has DECAYED (not just old-fashioned) among: walls or ceilings, floors, kitchen, bathroom. Two or more decayed: 1. None or one: 2. One new kitchen or bathroom in an otherwise old flat is still 2. Restored old parts in good order count as renovated.
B. If it is renovated, start at 4.
- Down to 3 when most rooms look cheap, badly done or in bad taste. One loud room or one cheap thing is still 4.
- Up to 5 when the flat as a whole is clearly nicer and better made than an ordinary renovation. Count the dated or cheap signs first: stepped plasterboard ceilings with rows of spotlights, glossy dark kitchen fronts, a moulded shower cabin or a shower curtain, a sink on a pedestal, shiny orange or worn flooring, dark hollow doors, patterned wallpaper, plastic ceiling panels, glossy stretch ceilings, visible pipes or cables. One small sign alone does not keep a nice flat from 5. Two or more signs mean 4. Plain, ordinary rooms with nothing attractive about them are 4 even without any sign.
- Up to 6 only when the design idea is in most of the rooms shown.
C. If you still hesitate between two categories, choose the lower one; between 1 and 2 too.
Also:
- Judge what stays after the sale: floors, walls, ceilings, mouldings, doors, windows, tiles, plumbing, built-in kitchen. Furniture, art, lamps, curtains and clutter leave with the owner.
- Good light, wide lenses and edited photos are not quality. Dark or poor photos are not a defect.
- Nearly finished counts as finished: missing lamps, sanitary ware, kitchen units, skirting or furniture are not a minus.
- Go by the whole flat. Ignore the building, the entrance and the view.
- """ + RENDERS + """
First write down what you see, the weak points first, then answer."""
CATEGORY_LEVELS = PLACE_LEVELS + ("ruined",)  # finished flats only: frames and works in progress keep their level


# The checklist (the user's yes, 15 Dec 2026, "lets try and test it for all"; data/version_test/grader2): the grader
# above described old flats right but often picked a renovated grade for them (by-eye old-but-livable or worse: 5 of 15
# right). Here the AI only rates each part, and the user's rules A-C of CATEGORY_PROMPT are applied in checklist_category.
# Alone it grades good renovations too low (by-eye modern: 15 of 42, today 27), so mix_categories uses it only to decide
# renovated or not. All 291 graded flats re-graded: by-eye agreement 63 -> 68 of 88, old flats 15 of 15, the user's 4
# checked flats right. Free re-score (AI appraiser held): learning 9.14 -> 8.68, tuned 7.04 -> 7.25, locked 11.54 -> 11.48.
USE_CHECKLIST = True
CHECKLIST_PARTS = ("floors", "walls_ceilings", "kitchen", "bathroom", "doors_windows")
CHECKLIST_PROMPT = """These are the photos of one flat for sale in Tbilisi. Be a strict appraiser, not a seller: sellers show the best side.
Do NOT give the flat a grade. Describe it, part by part.

First write down what you see, the weak points first.

Then, for each of these parts, say what state it is in:
floors; walls and ceilings; kitchen; bathroom; doors and windows.
- renovated: renewed in a renovation and in good order. Restored old features (parquet, doors, mouldings) in good order count as renovated.
- old_but_whole: not renewed for many years and it shows: old wallpaper, old tiles and plumbing, old kitchen units, old painted doors or windows, worn parquet or linoleum, a stain here or there. Whole and usable. Clean and tidy does not make an old part renovated.
- decayed: not just old but damaged: peeling, stained or water-marked walls or ceilings, holes or broken plaster, crumbling or cracked surfaces, broken, rotten or badly stained floors, rusty or crude exposed pipes, loose wires, a filthy or broken kitchen or bathroom. Damage in more than one spot makes the part decayed, even if the rest of it is only old.
- not_shown: no photo shows it.

Then:
- structural_damage: inside the flat itself, collapsing or deeply cracked walls or ceilings, sagging floors, a failing roof (hairline or plaster cracks are not this; nor is a worn balcony slab).
- cheap_or_bad_taste: in MOST rooms the renovation uses the cheapest materials with careless work, or is in bad taste (loud colours, gaudy tiles, heavy patterned wallpaper, showy ceilings), or has faults. One loud room or one cheap thing is "no".
- dated_or_cheap_signs: count these among the renovated parts: stepped plasterboard ceilings with rows of spotlights, glossy dark kitchen fronts, a moulded shower cabin or a shower curtain, a sink on a pedestal, shiny orange or worn flooring, dark hollow doors, patterned wallpaper, plastic ceiling panels, glossy stretch ceilings, visible pipes or cables.
- better_than_ordinary: the flat as a whole is clearly nicer and better made than an ordinary renovation, in a clean modern or a restored classic style, with a modern or well restored kitchen and bathroom. Plain, ordinary rooms with nothing attractive about them are "no".
- design_idea: ONE clear design idea runs through most rooms shown (colours, ceilings, floors and doors planned together, or original features restored and set off in every room), or the materials are expensive and custom made throughout. A clean new renovation alone is "no".

Also:
- Judge what stays after the sale: floors, walls, ceilings, mouldings, doors, windows, tiles, plumbing, built-in kitchen. Furniture, art, lamps, curtains and clutter leave with the owner.
- Good light, wide lenses and edited photos are not quality. Dark or poor photos are not a defect.
- Nearly finished counts as finished: missing lamps, sanitary ware, kitchen units, skirting or furniture are not a minus.
- Some photos may be computer renders or virtually staged rooms (perfect light, placed furniture and decor): ignore them completely and judge only the real photographs. Ignore the building, the entrance and the view too."""
PartState = Literal["renovated", "old_but_whole", "decayed", "not_shown"]


class Checklist(BaseModel):
    seen: list[str] = Field(description="Up to 8 short facts about floors, walls, ceilings, doors, kitchen and bathroom: "
                                        "material, workmanship, wear, look; weak points first")
    floors: PartState
    walls_ceilings: PartState
    kitchen: PartState
    bathroom: PartState
    doors_windows: PartState
    structural_damage: Literal["yes", "no"]
    cheap_or_bad_taste: Literal["yes", "no"]
    dated_or_cheap_signs: int = Field(description="How many of the listed signs are seen")
    better_than_ordinary: Literal["yes", "no"]
    design_idea: Literal["yes", "no"]


def checklist_category(c):
    """The user's rules (CATEGORY_PROMPT A-C) on one checklist: 2+ decayed parts 1, most parts old 2, else renovated 4,
    cheap or bad taste 3, better made with at most one dated sign 5, with a design idea 6; structural damage 0."""
    if c.structural_damage == "yes":
        return 0
    shown = [getattr(c, p) for p in CHECKLIST_PARTS if getattr(c, p) != "not_shown"]
    decayed = shown.count("decayed")
    if decayed >= 2:
        return 1
    if shown and (decayed + shown.count("old_but_whole")) * 2 > len(shown):
        return 2
    if c.cheap_or_bad_taste == "yes":
        return 3
    if c.better_than_ordinary == "yes" and c.dated_or_cheap_signs <= 1:
        return 6 if c.design_idea == "yes" else 5
    return 4


def checklist_reason(c):
    """A short reason from a checklist (a dict): the parts that are not renovated, then the first facts seen."""
    words = {"floors": "floors", "walls_ceilings": "walls/ceilings", "kitchen": "kitchen", "bathroom": "bathroom",
             "doors_windows": "doors/windows"}
    parts = ", ".join(f"{words[p]} {c[p].replace('_', ' ')}" for p in CHECKLIST_PARTS
                      if c[p] in ("old_but_whole", "decayed"))
    return "; ".join(x for x in [parts] + list(c.get("seen") or [])[:2] if x)[:200]


class Category(BaseModel):
    seen: list[str] = Field(description="Up to 8 short facts about floors, walls, ceilings, doors, kitchen and bathroom: "
                                        "material, workmanship, wear, look")
    looks: Literal["beautiful", "nice", "plain", "ugly"] = Field(description="How the fixed parts of the flat look")
    made: Literal["expensive", "good", "ordinary", "cheap"] = Field(description="Materials and workmanship")
    wear: Literal["none", "a little", "a lot", "broken"] = Field(description="Wear and damage")
    category: Literal[0, 1, 2, 3, 4, 5, 6] = Field(description="The category number")
    reason: str = Field(description="At most 25 words")


def _category_looks(images, model, votes, note=""):
    """Today's grader: each look picks the category itself (CATEGORY_PROMPT). {"looks", "category", "reason"} or None."""
    import contextvars

    def look(n):
        shown = images[::-1] if n % 2 else images  # every second look sees the photos in the other order
        content = [{"type": "text", "text": _with_note(CATEGORY_PROMPT, note)}] + \
                  [{"type": "image_url", "image_url": {"url": i}} for i in shown]
        out = model.with_structured_output(Category, include_raw=True).invoke([{"role": "user", "content": content}])
        _count(getattr(model, "model", None) or getattr(model, "model_name", "?"),
               getattr(out["raw"], "usage_metadata", None) or {})
        return out["parsed"] if isinstance(out["parsed"], Category) else None
    contexts = [contextvars.copy_context() for _ in range(votes)]
    with ThreadPoolExecutor(votes) as pool:
        seen = [x for x in pool.map(lambda n: contexts[n].run(_try, look, n), range(votes)) if x]
    if len(seen) < 2:
        return None
    middle = sorted(x.category for x in seen)[(len(seen) - 1) // 2]
    return {"looks": [x.category for x in seen], "category": middle,
            "reason": next(x.reason for x in seen if x.category == middle)}


def _checklist_looks(images, model, votes, note=""):
    """The checklist grader: each look rates the parts (CHECKLIST_PROMPT), checklist_category decides. Or None."""
    import contextvars

    def look(n):
        shown = images[::-1] if n % 2 else images
        content = [{"type": "text", "text": _with_note(CHECKLIST_PROMPT, note)}] + \
                  [{"type": "image_url", "image_url": {"url": i}} for i in shown]
        out = model.with_structured_output(Checklist, include_raw=True).invoke([{"role": "user", "content": content}])
        _count(getattr(model, "model", None) or getattr(model, "model_name", "?"),
               getattr(out["raw"], "usage_metadata", None) or {})
        return out["parsed"] if isinstance(out["parsed"], Checklist) else None
    contexts = [contextvars.copy_context() for _ in range(votes)]
    with ThreadPoolExecutor(votes) as pool:
        seen = [x for x in pool.map(lambda n: contexts[n].run(_try, look, n), range(votes)) if x]
    if len(seen) < 2:
        return None
    cats = [checklist_category(x) for x in seen]
    middle = sorted(cats)[(len(cats) - 1) // 2]
    return {"looks": cats, "category": middle, "reason": checklist_reason(seen[cats.index(middle)].model_dump())}


def mix_categories(today, checklist):
    """The checklist decides whether the flat is renovated at all: when either grader puts it at 2 or below (old but
    livable, unlivable, structural damage), the checklist's grade counts; when both call it renovated, today's grade
    (3-6) counts, as the checklist grades good renovations too low."""
    if not checklist:
        return today
    if today and today["category"] > 2 and checklist["category"] > 2:
        return today
    if not today and checklist["category"] > 2:
        return None
    return {**checklist, "checklist": True}


def subject_category(photo_urls, level, model, votes=CATEGORY_VOTES, note=""):
    """{"looks": [4, 4, 5], "category": the middle one, "reason"} for a finished flat; None when the level is not a
    finished one or fewer than two looks could be read (the flat then keeps its level). With USE_CHECKLIST, today's
    grader and the checklist both look (the checklist after it) and mix_categories decides."""
    if level not in CATEGORY_LEVELS:
        return None
    images = _spread_photos(photo_urls)
    if not images:
        return None
    today = _category_looks(images, model, votes, note)
    if not USE_CHECKLIST:
        return today
    return mix_categories(today, _checklist_looks(images, model, votes, note))


def category_line(found):
    """The category in words, for the AIs that read the flat's facts."""
    return f"{found['category']} of 6, {CATEGORY_NAMES[found['category']]} ({found['reason']})"


# A pre-1921 house's class when it was built (the user, 15 Dec 2026: "its more about class of building - initially when
# built was it high class or low class"; "pay attention to ceiling height and windows not renovation level"): a
# merchant's or noble's city house against a simple yard house. Wear and renovation are left out on purpose: a first
# try that judged wear called good houses low for a worn stairwell. The user checked 50 random market ads: about 90%
# right. Flash Lite, 3 looks, the class most looks give. Priced by estimate.house_class_factor.
HOUSE_CLASS_PROMPT = """These are the photos of one apartment for sale in an OLD house in Tbilisi. Judge how the HOUSE WAS BUILT, not
how it is kept or renovated. IGNORE COMPLETELY: the renovation, furniture, paint, floors, kitchen, bathroom, and any
wear, dirt, peeling plaster or shabby stairwell. A fresh renovation does not make a house high class, and a worn,
dated or shabby one does not make it low class.
Look at two things above all:
1. Ceiling height. Compare with the doors (an ordinary door is about 2.1 m): low (under about 2.8 m), normal (about
   2.8-3.2 m), high (about 3.2-3.8 m), very high (over about 3.8 m).
2. Windows of the rooms: their size and proportion (small; ordinary; tall: much taller than wide, reaching near the
   ceiling), and how many a room has.
Fixed details count too: moulded cornices or ceiling rosettes, wide or double doors, arched or decorated window
openings, a decorated facade, stone stairs or iron railings, French balconies.
First: is this a house built before about 1921? A Soviet block (Khrushchev, Stalin-era, panel) or a new building is
"no"; "unclear" if the photos cannot tell.
Then its build class:
- high: high or very high ceilings AND tall windows (a merchant's or city house), whatever its state;
- low: low or normal ceilings with small or ordinary windows (a simple yard house, low rooms, small windows), however
  nicely renovated;
- unclear: the photos do not show the ceilings and windows well enough."""
HOUSE_CLASS_PHOTOS = 16  # spread over the whole listing, as in the test on the market ads
HOUSE_CLASS_VOTES = 3


class HouseClass(BaseModel):
    pre_1921: Literal["yes", "no", "unclear"]
    ceiling: Literal["low", "normal", "high", "very_high", "not_shown"]
    window_size: Literal["small", "ordinary", "tall", "not_shown"]
    windows_per_room: Literal["one", "two_or_more", "mixed", "not_shown"]
    fixed_details: Literal["yes", "no", "not_shown"] = Field(
        description="cornices, rosettes, wide doors, arched windows, decorated facade, iron railings")
    build_class: Literal["high", "low", "unclear"]
    evidence: str = Field(description="At most 30 words, about ceilings and windows only")


def subject_house_class(photo_urls, model, votes=HOUSE_CLASS_VOTES):
    """{"pre_1921", "build_class", "looks": [[pre_1921, build_class], ...], "evidence"}: what most looks say; None
    without photos or when fewer than two looks could be read. build_class is "high" or "low" only for a pre-1921
    house most looks agree on, else None."""
    import contextvars
    from collections import Counter
    urls = list(photo_urls)
    if len(urls) > HOUSE_CLASS_PHOTOS:
        urls = [urls[round(i * (len(urls) - 1) / (HOUSE_CLASS_PHOTOS - 1))] for i in range(HOUSE_CLASS_PHOTOS)]
    with ThreadPoolExecutor(6) as pool:
        images = [x for x in pool.map(lambda u: _try(_smaller, u), urls) if x]
    if not images:
        return None

    def look(_):
        content = [{"type": "text", "text": HOUSE_CLASS_PROMPT}] + \
                  [{"type": "image_url", "image_url": {"url": i}} for i in images]
        out = model.with_structured_output(HouseClass, include_raw=True).invoke([{"role": "user", "content": content}])
        _count(getattr(model, "model", None) or getattr(model, "model_name", "?"),
               getattr(out["raw"], "usage_metadata", None) or {})
        return out["parsed"]
    contexts = [contextvars.copy_context() for _ in range(votes)]
    with ThreadPoolExecutor(votes) as pool:
        seen = [x for x in pool.map(lambda n: contexts[n].run(_try, look, n), range(votes)) if x]
    if len(seen) < 2:
        return None
    pre, n_pre = Counter(x.pre_1921 for x in seen).most_common(1)[0]
    cls, n_cls = Counter(x.build_class for x in seen).most_common(1)[0]
    pre = pre if n_pre * 2 > len(seen) else "unclear"
    cls = cls if pre == "yes" and cls in ("high", "low") and n_cls * 2 > len(seen) else None
    return {"pre_1921": pre, "build_class": cls, "looks": [[x.pre_1921, x.build_class] for x in seen],
            "evidence": next((x.evidence for x in seen if x.build_class == cls), seen[0].evidence)}


def house_class_line(found):
    """The house class in words, for the AIs that read the flat's facts."""
    if not found or not found.get("build_class"):
        return "pre-1921 house class from the photos: " + ("not a pre-1921 house" if found and found["pre_1921"] == "no"
                                                            else "unclear")
    return (f"pre-1921 house class from the photos: {found['build_class']} ({found['evidence']})\n"
            f"house_class: {found['build_class']}")


class EraCache(LevelCache):
    """listing id -> {"era", "building_class", "building_shown", "checked"} (data/photo_eras.json)."""

    def __init__(self, path=ERA_CACHE):
        super().__init__(path)

    def put(self, listing_id, era, model_name):
        with self.lock:
            self.data[str(listing_id)] = {"era": era.era, "building_class": era.building_class,
                                          "building_shown": era.building_shown,
                                          "model": model_name.split(":")[-1], "checked": date.today().isoformat()}


def label_comparable_eras(listings, model, cache):
    """Set listing["era"] and listing["building_class"] from each listing's photos (cache first). Returns how many
    were newly checked."""
    todo = [x for x in listings if not cache.get(x["id"])]

    def check(listing):
        urls = [i.get("large") for i in listing.get("images") or [] if isinstance(i, dict) and i.get("large")]
        with PARALLEL_CHECKS, tracing_context(enabled=False):
            try:
                seen = assess_era(urls, model, max_photos=COMPARABLE_PHOTOS, small=True)
            except Exception:
                return 0
        if seen:
            cache.put(listing["id"], seen, COMPARABLE_MODEL)
            return 1
        return 0

    with ThreadPoolExecutor(8) as pool:
        checked = sum(pool.map(check, todo))
    if checked:
        cache.save()
    for x in listings:
        hit = cache.get(x["id"])
        if hit:
            x["era"], x["building_class"] = hit["era"], hit["building_class"]
    return checked

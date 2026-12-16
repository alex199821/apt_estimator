"""What the agent finds out about a flat on its own before it quotes (the user, 11 Dec 2026: the agent gathers what
it needs itself, and asks the owner only specific questions it cannot settle).

- other_listings: the same flat posted again. Agents repost a flat under other addresses, floor counts and
  details (apt_042: listed on Kapaneli, 16 floors; a repost names Datuashvili, commercial status, no balcony).
- street_buildings: the buildings on a street in the crawl, by number of floors: house numbers, complex names
  and build years their listings state.
- korter: korter.ge's complexes (data/korter_complexes.json, the user's export): address, developer, class,
  completion year.
- web_search: Google (Gemini with Google Search grounding), for building facts the listings leave open or
  contradict (the user, 11 Dec 2026: "can't [we] perform a google search for questions like that, instead of asking
  owners"; apt_076: two listings said 21 and 23 floors, the developer's site says Blox Avlabari has 22). Every
  sentence with a money or valuation word is dropped from its answer, as from the listings' texts. NOT USED by the
  agents: removed 11 Dec 2026 at the user's word ("if search does not improve accuracy lets remove that"); run
  1932 with it: within 5% 49 vs 48, median 6.0% vs 5.7%, owner questions 127 -> 75.

Every price and phone number is removed from what these return: the asking price is never an input.
Sources: the full crawl (data/market_full.json.gz, 10 Dec 2026) with the complex names and house numbers Gemini
read from each listing (data/building_names.json).
"""
from collections import Counter, defaultdict
from difflib import SequenceMatcher
from functools import lru_cache
import gzip
import json
from pathlib import Path
import re

from apartment_estimator import streets

DATA = Path(__file__).resolve().parents[2] / "data"
BUILDING = {1: "old", 2: "new", 3: "under construction"}
CONDITION = {1: "newly renovated", 2: "old renovated", 3: "renovation in progress", 4: "repairing",
             5: "white frame", 6: "black frame", 7: "green frame"}
NOW = 2026

# A sentence with a number and a money or valuation word is dropped whole ("price $55,000", "installment 550 GEL a
# month", "bank valuation: 185,000": reposts sometimes state the bank's figure, the test's answer); any other
# number of 10,000 or more is blanked ("💲 285 000", "for sale at 167,000"). Areas, floors and years stay.
MONEY = re.compile(r"\$|💲|💰|💵|usd|dollar|დოლარ|ლარ|\bgel\b|₾|€|\beur|price|ფას|цен|стоимост|installment|"
                   r"განვადებ|თანხ|ათას|\d\s*k\b|negotiable|ვაჭრ|торг|bank|ბანკ|банк|apprais|valuat|შეფას|оцен|"
                   r"sale at|for sale for|selling for|იყიდება\s*\d", re.I)
BIG_NUMBER = re.compile(r"(?<![\d.,])\d{1,3}(?:[ ,.\u00a0]\d{3})+(?![\d])|(?<![\d.,])\d{5,}(?![\d])")
PHONE = re.compile(r"\+?\d[\d \-()]{7,}\d")

# A completion year in a listing's text (Georgian, English, Russian)
YEAR = r"(19[5-9]\d|20[0-3]\d)"
P_YEAR = [
    rf"{YEAR}\s*(?:წელს|წ\.?)\s*(?:აშენებულ|აგებულ|ჩაბარებულ|დასრულებულ|აშენდა|ჩაბარდა)",
    rf"(?:აშენებულია|აშენდა|ჩაბარდა|ჩაბარებულია|დასრულდა)\s*{YEAR}",
    rf"(?:built|completed|constructed|commissioned|handed over|put into operation)\s*(?:in\s*)?(?:the\s*year\s*)?{YEAR}",
    rf"{YEAR}\s*(?:-?year)?\s*(?:built|construction|completed)",
    rf"(?:построен|сдан|постройки)\s*(?:в\s*)?{YEAR}",
    rf"(?:year of construction|construction year|year built)\s*[:\-–]?\s*{YEAR}",
    rf"(?:აშენების\s*წელი|ჩაბარების\s*წელი)\s*[:\-–]?\s*{YEAR}",
]
P_AGO = [r"(\d{1,2})\s*(?:წლის\s*წინ)\s*(?:აშენებ|აგებ|ჩაბარ|დასრულ)",
         r"(?:აშენებულია|აშენდა|ჩაბარდა)\s*(\d{1,2})\s*წლის\s*წინ",
         r"(?:built|completed|constructed|handed over)\s*(\d{1,2})\s*years?\s*ago"]
P_BUILDING_NOW = r"მშენებარე|under construction|being built|строящ"


def build_year(text):
    """The year the building was finished, as a listing's text states it (NOW + 1 when under construction)."""
    t = (text or "").lower()
    for p in P_YEAR:
        m = re.search(p, t)
        if m:
            return int(m.group(1))
    for p in P_AGO:
        m = re.search(p, t)
        if m and 0 < int(m.group(1)) <= 40:
            return NOW - int(m.group(1))
    return NOW + 1 if re.search(P_BUILDING_NOW, t) else None


def clean(text, limit=700):
    """A listing's text without prices or phone numbers."""
    parts = re.split(r"(?<=[.!?;])\s+|\n+", text or "")
    kept = [p.strip() for p in parts if p.strip() and not (MONEY.search(p) and re.search(r"\d", p))]
    text = PHONE.sub("[phone]", " ".join(kept))
    return BIG_NUMBER.sub(lambda m: m.group(0) if _small(m.group(0)) else "[number]", text)[:limit]


def _small(number):
    """A number under 10,000 written with a separator ("1.5", "164. 5" is not matched): kept."""
    digits = re.sub(r"\D", "", number)
    return len(digits) <= 4


@lru_cache(maxsize=1)
def crawl():
    return json.load(gzip.open(DATA / "market_full.json.gz"))["listings"]


@lru_cache(maxsize=1)
def _by_street():
    out = defaultdict(list)
    for x in crawl():
        out[x.get("street_id")].append(x)
    return out


@lru_cache(maxsize=1)
def read_names():
    """Listing ID -> what Gemini read from its text: complex_name, developer, house_number, block."""
    path = DATA / "building_names.json"
    return json.loads(path.read_text()) if path.exists() else {}


@lru_cache(maxsize=1)
def korter_table():
    path = DATA / "korter_complexes.json"
    return json.loads(path.read_text())["complexes"] if path.exists() else []


def house_number(address):
    m = re.search(r"\s(\d+[ა-ჰa-zA-Z]?)(?:/\d+)?\s*$", address or "")
    return m.group(1) if m and m.group(1) != "0" else None


def row(x, text_limit=700):
    """One crawl listing as the agent sees it: facts and text, no price."""
    b = read_names().get(str(x["id"])) or {}
    return {k: v for k, v in {
        "listing_id": x["id"], "neighbourhood": x.get("urban_name"), "address": x.get("address"),
        "area": x.get("area"), "floor": f"{x.get('floor')}/{x.get('total_floors')}",
        "building": BUILDING.get(x.get("status_id")), "condition": CONDITION.get(x.get("condition_id")),
        "rooms": x.get("room"), "bedrooms": x.get("bedroom"), "updated": (x.get("last_updated") or "")[:10],
        "complex_named": b.get("complex_name"), "developer_named": b.get("developer"),
        "house_number": b.get("house_number") or house_number(x.get("address")), "block": b.get("block"),
        "build_year_in_text": build_year(x.get("text")), "text": clean(x.get("text"), text_limit),
    }.items() if v not in (None, "", [])}


INFORMATIVE = re.compile(r"commerc|კომერცი|non-residential|არასაცხოვრ|balcon|აივან|loggia|ლოჯი|built|აშენ|ჩაბარ|"
                         r"complex|კომპლექს|project|პროექტ|block|ბლოკ|corpus|კორპუს|developer|დეველოპ|street|ქუჩ|"
                         r"№|#|\bno\.|floor|სართულ|stor|year|წელ|status|სტატუს|renovat|რემონტ|frame|კარკას|"
                         r"view|ხედ|yard|ეზო|terrace|ტერას|attic|მანსარდ|basement|სარდაფ|cadastr|საკადასტრ", re.I)


def other_listings(district, area, floor, urban_id=None, street_id=None, rooms=None, texts=25, others=8):
    """Listings in the crawl that may be the same flat: same district and floor, area within 1.5 m² (2% for big
    flats); the number of floors, street and neighbourhood may differ (agents get them wrong).
    -> {"same_street": every one on the flat's street, summed up (addresses, floor counts, house numbers,
    complex names and build years stated) with its distinct texts, the most informative first;
    "elsewhere": the closest ones on other streets, one row each}."""
    tol = max(1.5, area * 0.02)
    found = [x for x in crawl() if x.get("district_name") == district and x.get("floor") == floor
             and abs((x.get("area") or 0) - area) <= tol]
    here = [x for x in found if street_id and x.get("street_id") == street_id]
    rest = sorted((x for x in found if x not in here),
                  key=lambda x: (x.get("urban_id") != urban_id, bool(rooms) and str(x.get("room")) != str(rooms),
                                 abs((x.get("area") or 0) - area)))
    rows = [row(x, 350) for x in here]
    distinct = {}
    for r in rows:
        key = re.sub(r"\W", "", (r.get("text") or "").lower())[:150]
        if key:
            distinct.setdefault(key, r)
    best = sorted(distinct.values(), key=lambda r: -(len(INFORMATIVE.findall(r["text"])) + len(r["text"]) / 300))
    same = {k: v for k, v in {
        "listings": len(here), "listing_ids": [x["id"] for x in here],
        "first_and_last_update": [min(r.get("updated", "") for r in rows), max(r.get("updated", "") for r in rows)] if rows else None,
        "addresses": dict(Counter(r.get("address") for r in rows).most_common(5)),
        "floor_counts": dict(Counter(r["floor"] for r in rows).most_common(5)),
        "areas": dict(Counter(r.get("area") for r in rows).most_common(5)),
        "rooms_bedrooms": dict(Counter(f"{r.get('rooms')}/{r.get('bedrooms')}" for r in rows).most_common(3)),
        "house_numbers": dict(Counter(r["house_number"] for r in rows if r.get("house_number")).most_common(5)),
        "complex_names": dict(Counter(r["complex_named"] for r in rows if r.get("complex_named")).most_common(4)),
        "build_years": dict(Counter(r["build_year_in_text"] for r in rows if r.get("build_year_in_text")).most_common(4)),
        "texts": [{"listing_id": r["listing_id"], "floor": r["floor"], "address": r.get("address"), "text": r["text"]}
                  for r in best[:texts]],
    }.items() if v not in (None, {}, [])}
    elsewhere, seen = [], set()
    for x in rest:
        r = row(x, 400)
        key = re.sub(r"\W", "", (r.get("text") or "").lower())[:150] or r["listing_id"]
        if key in seen:
            continue
        seen.add(key)
        elsewhere.append(r)
        if len(elsewhere) >= others:
            break
    return {"same_street": same, "elsewhere": elsewhere}


def street_ids(street, district=None):
    """(urban_id, street_id) of every street in the crawl whose name matches, in the district when given."""
    # By surname, numbers and kind (streets._fits), never any one word: on 16 Dec 2026 a name pulled in other
    # streets for 38% of the table's street names ("Zurab and Teimuraz Zaldastanishvili" -> King Teimuraz St)
    districts = streets.table().get("districts", {})
    return {(f[0], f[3]) for f in streets._top_fits(street) if not district or districts.get(str(f[0])) == district}


def street_buildings(street, district=None, limit=12):
    """The buildings on a street, grouped by neighbourhood and number of floors, most listed first: how many
    listings, old or new, the house numbers, complex names and build years their listings state, and two texts."""
    places = street_ids(street, district)
    groups = defaultdict(list)
    for u, sid in places:
        for x in _by_street().get(sid, []):
            if x.get("urban_id") == u:
                groups[(x.get("urban_name"), x.get("total_floors"))].append(x)
    out = []
    for (urban, floors), xs in sorted(groups.items(), key=lambda g: -len(g[1]))[:limit]:
        names = [read_names().get(str(x["id"])) or {} for x in xs]
        years = Counter(y for y in (build_year(x.get("text")) for x in xs) if y)
        out.append({k: v for k, v in {
            "neighbourhood": urban, "floors": floors, "listings": len(xs),
            "building": dict(Counter(BUILDING.get(x.get("status_id")) for x in xs)),
            "house_numbers": dict(Counter(n.get("house_number") or house_number(x.get("address"))
                                          for n, x in zip(names, xs)).most_common(6)),
            "complex_names": dict(Counter(n["complex_name"] for n in names if n.get("complex_name")).most_common(4)),
            "build_years": dict(years.most_common(5)),
            "example_texts": [clean(x.get("text"), 250) for x in xs[:2]],
        }.items() if v not in (None, {}, [])})
        out[-1].get("house_numbers", {}).pop(None, None)
    return {"streets_matched": len(places), "buildings": out} if places else {"streets_matched": 0, "buildings": []}


def korter(query, limit=8):
    """korter.ge complexes whose name matches the query, or whose address has its street and house number."""
    q = (query or "").strip()
    num = re.search(r"\b(\d+[a-zა-ჰ]?)\b", q)
    mine = streets._parts(re.sub(r"\d+", " ", q))[0]
    qn = re.sub(r"[^0-9a-zა-ჰ]", "", q.lower())
    hits = []
    for c in korter_table():
        name = re.sub(r"[^0-9a-zა-ჰ]", "", (c.get("name") or "").lower())
        by_name = len(qn) >= 4 and name and (qn in name or name in qn or SequenceMatcher(None, qn, name).ratio() >= 0.85)
        address = c.get("address") or ""
        theirs = streets._parts(re.sub(r"\d+", " ", address))[0]  # the same surname, not any shared word
        on_street = bool(mine) and bool(theirs) and streets._same_surname(mine[0], theirs[0])
        same_number = bool(num) and re.search(rf"\b{re.escape(num.group(1))}\b", address) is not None
        if by_name or on_street:  # the street's other complexes too: they place and date the neighbours
            hits.append((0 if by_name or same_number else 1, c))
    hits.sort(key=lambda h: h[0])
    return [{k: c.get(k) for k in ("name", "address", "district", "developer", "korter_class", "completion",
                                    "build_status", "url")} for _, c in hits[:limit]]


WEB_CACHE = DATA / "web_search.json"
WEB_TIMEOUT = 120  # seconds for the whole search, however the model's connection behaves
WEB_PROMPT = """Search Google to answer a question about a residential building or complex in Tbilisi, Georgia.
Give facts only: its number of floors (above ground), house numbers, the street its entrance is on, the complex
and developer name, the year it was finished, its class or type, what is on its ground floor. For each fact name
the site that states it, and say when sites disagree; the developer's own site and korter.ge come before
apartment listings. Use at most 3 searches. Never give a price, a price per m2, a rent, a valuation or any other sum of money, and never
quote an apartment listing. Answer in English, in under 150 words; say plainly when nothing was found.

Question: {question}"""
_web_lock = __import__("threading").Lock()


def _web_clean(text):
    """The answer without sums of money, valuations, links or phone numbers: a line or sentence with a money or
    valuation word is dropped whole, whatever its numbers."""
    lines, dropped = [], 0
    for line in (text or "").splitlines():
        parts = [p for p in re.split(r"(?<=[a-z0-9\)][.!?;])\s+(?=[A-Z*])", line) if p.strip()]
        kept = [p for p in parts if not MONEY.search(p)]
        dropped += len(parts) - len(kept)
        if kept:
            lines.append(" ".join(kept))
    text = re.sub(r"https?://\S+", "", "\n".join(lines))
    text = PHONE.sub("[phone]", text)
    return BIG_NUMBER.sub(lambda m: m.group(0) if _small(m.group(0)) else "[number]", text), dropped


def web_search(question, model=None):
    """Google's answer to a question about a building: {answer, searched, sources}, every price removed.
    Answers are kept in data/web_search.json, so a question is searched once."""
    import contextvars
    from concurrent.futures import ThreadPoolExecutor, TimeoutError as Timeout
    from apartment_estimator.model import get_model
    key = re.sub(r"\s+", " ", (question or "").strip().lower())
    if not key:
        return {"error": "empty question"}
    with _web_lock:
        cache = json.loads(WEB_CACHE.read_text()) if WEB_CACHE.exists() else {}
    if key in cache:
        return cache[key]
    # Low thinking and "at most 3 searches": Google bills each query; with full thinking the model ran a median of
    # 11 queries per question, up to 42 (run 1932: 2,618 queries for 115 flats); low: 3-6, the same facts found
    search = (model or get_model(timeout=60)).model_copy(update={"thinking_level": "low"})
    search = search.bind_tools([{"google_search": {}}])
    pool = ThreadPoolExecutor(1)
    ctx = contextvars.copy_context()  # the call stays in the flat's trace
    try:
        reply = pool.submit(ctx.run, search.invoke, WEB_PROMPT.format(question=question)).result(timeout=WEB_TIMEOUT)
    except Timeout:
        return {"error": f"the search took over {WEB_TIMEOUT} s"}
    except Exception as e:
        return {"error": f"{type(e).__name__}: {str(e)[:200]}"}
    finally:
        pool.shutdown(wait=False)
    grounding = reply.response_metadata.get("grounding_metadata") or {}
    answer, dropped = _web_clean(reply.text)
    out = {"answer": answer.strip() or "nothing found",
           "searched": grounding.get("web_search_queries") or [],
           "sources": list(dict.fromkeys(c.get("web", {}).get("title") for c in grounding.get("grounding_chunks", [])
                                         if c.get("web", {}).get("title")))[:10]}
    if dropped:
        out["removed"] = f"{dropped} sentences about money or valuations"
    with _web_lock:
        cache = json.loads(WEB_CACHE.read_text()) if WEB_CACHE.exists() else {}
        cache[key] = out
        WEB_CACHE.write_text(json.dumps(cache, ensure_ascii=False, indent=1))
    return out

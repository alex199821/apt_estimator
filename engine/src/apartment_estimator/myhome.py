"""Reading live listings from myhome.ge.

The site puts each page's data as JSON inside the page (the <script id="__NEXT_DATA__"> tag), so we read
the public pages a browser reads and parse that JSON. Its own API (api-statements.tnet.ge) answers
401 Unauthorized to outside requests; we don't use it. robots.txt allows /en/real-estate and says
ai-input=yes, ai-train=no: listings may be the input of one person's estimate, not training data.

Found on 8 Dec 2026:
- A search page holds 24 listings; the price in USD is price["2"] (1 = GEL, 3 = EUR).
- Building age is status_id (1 old, 2 new, 3 under construction). The list field is_old is false
  for every listing and does not mean building age.
- Condition is on the listing's own page, as condition_id (see estimate.CONDITION_ID). The search takes
  conditions=<id> as a filter (checked on 9 Dec 2026: 14 of 14 listings matched their own page), so one
  search per condition labels every listing without opening its page.
- A page takes 6-10 s to arrive, so pages are fetched a few at a time (PARALLEL).
- The page loads a Cloudflare bot check. If plain requests get challenged, run from a residential
  connection or fetch the pages with a real browser (Playwright) and pass the HTML to parse_*.
"""
from concurrent.futures import ThreadPoolExecutor
import hashlib
import json
import os
from pathlib import Path
import re
import threading
import time

import httpx

BASE = "https://www.myhome.ge"
UA = ("Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/131.0 Safari/537.36")
PAUSE = 1.0     # seconds each request slot waits after a page
PARALLEL = 8    # pages in flight at once, for the whole program: with ~7 s per page, about 1 page a second
CONDITIONS = range(1, 8)  # myhome condition IDs, see estimate.CONDITION_ID
# Searches and listings kept on disk this many hours (0 = always fresh). The site gives about 1 page a second, so a
# blind test's ~1,600 search pages took ~25 minutes on every run; the market does not move within a day. Set by
# scripts/blind_test.py (12 h); live quotes default to fresh.
CACHE_DIR = Path(__file__).resolve().parents[2] / "data" / "myhome_cache"


def _cached(kind, key, fetch):
    """fetch()'s parsed result, kept on disk for MYHOME_CACHE_HOURS."""
    hours = float(os.environ.get("MYHOME_CACHE_HOURS") or 0)
    if hours <= 0:
        return fetch()
    path = CACHE_DIR / kind / (hashlib.sha1(key.encode()).hexdigest()[:20] + ".json")
    try:
        if time.time() - path.stat().st_mtime < hours * 3600:
            return json.loads(path.read_text())
    except (OSError, ValueError):
        pass
    value = fetch()
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(f"{path.name}.{threading.get_ident()}.tmp")
    tmp.write_text(json.dumps(value, ensure_ascii=False))
    tmp.replace(path)
    return value

# Neighbourhood (urban) IDs for Tbilisi, read from the site's location filter on 8 Dec 2026.
URBAN_IDS = {
    "vake": 38, "vashlijvari": 39, "vedzisi": 40, "tkhinvali": 41, "turtle lake": 42, "lisi lake": 43,
    "mukhatgverdi": 44, "mukhattskaro": 45, "nutsubidze plateau": 46, "saburtalo": 47, "bagebi": 28,
    "digomi 1-9": 30, "sop. dighomi": 48, "dighomi tchala": 106, "koshigora": 111, "didgori": 121,
    "didi digomi": 29, "elia": 63, "vera": 64, "krtsanisi": 65, "mtatsminda": 66, "sololaki": 67,
    "abanotubani": 61, "avlabari": 62, "tsavkis valley": 107, "ortachala": 57, "didube": 23,
    "digomi": 24, "kukia": 25, "chugureti": 27, "ivertuban": 103, "svanetis ubani": 26, "lotkini": 8,
    "gldani": 2, "gldanula": 3, "tbilisi sea": 5, "temqa": 6, "koniaki dasakhleba": 7, "mukhiani": 9,
    "nadzaladevi": 10, "avshniani": 120, "avchala": 1, "zahesi": 4, "gldani village": 12, "sanzona": 11,
    "isani": 53, "moscow ave": 78, "varketili": 52, "lilo": 54, "mesame masivi": 55, "africa": 117,
    "navtlugi": 56, "airport dasakhleba": 49, "dampalo dasakhleba": 50, "vazisubani": 51, "orkhevi": 58,
    "samgori": 59, "ponichala": 60,
}


class BlockedError(RuntimeError):
    """The page came back without its data (a bot check or a changed site)."""


def next_data(html):
    m = re.search(r'<script id="__NEXT_DATA__"[^>]*>(.*?)</script>', html, re.S)
    if not m:
        raise BlockedError("No __NEXT_DATA__ on the page: probably a bot check.")
    return json.loads(m.group(1))


def queries(data):
    return data["props"]["pageProps"]["dehydratedState"]["queries"]


def parse_search(html):
    # The search results are the "statements list" query; the second list query on the page is the
    # developers' carousel (owner_type=developer), which is not part of the results.
    for q in queries(next_data(html)):
        key = json.dumps(q.get("queryKey"))
        if '"statements"' in key and '"list"' in key and "developer" not in key:
            return q["state"]["data"]["data"]["data"]
    return []


def parse_listing(html):
    for q in queries(next_data(html)):
        data = (q.get("state") or {}).get("data") or {}
        statement = (data.get("data") or {}).get("statement") if isinstance(data, dict) else None
        if statement:
            return statement
    raise BlockedError("The listing page has no listing data (deleted, or a bot check).")


def listing_id(link_or_id):
    # https://www.myhome.ge/en/pr/26921751/... , .../real-estate/...-26921751/ , or just 26921751
    found = re.findall(r"\d{6,}", str(link_or_id))
    if not found:
        raise ValueError(f"No listing ID in {link_or_id!r}")
    return int(found[-1] if "real-estate/" in str(link_or_id) else found[0])


class Client:
    slots = threading.Semaphore(PARALLEL)  # shared by every client, so parallel estimates stay polite

    def __init__(self, http=None):
        self.http = http or httpx.Client(headers={"User-Agent": UA, "Accept-Language": "en"},
                                         timeout=45, follow_redirects=True,
                                         limits=httpx.Limits(max_connections=PARALLEL))
        self.listing_cache = {}

    def get(self, path, params=None, tries=4):
        # The site sometimes takes over 30 s for a page, answers 5xx or shows a bot check: wait, try again
        for attempt in range(tries):
            try:
                with self.slots:
                    r = self.http.get(BASE + path, params=params)
                    time.sleep(PAUSE)
                if r.status_code < 500 and (r.status_code >= 400 or "__NEXT_DATA__" in r.text):
                    r.raise_for_status()
                    return r.text
                if r.status_code < 500:  # a bot check page instead of the listing: wait, then ask again
                    error = BlockedError("No __NEXT_DATA__ on the page: probably a bot check.")
                else:
                    error = httpx.HTTPStatusError(f"{r.status_code} from myhome.ge", request=r.request,
                                                  response=r)
            except (httpx.TimeoutException, httpx.TransportError) as e:
                error = e
            if attempt < tries - 1:
                time.sleep(10 * (attempt + 1))
        raise error

    def search(self, urban_id, area_from, area_to, pages=2, status_id=None):
        """Apartments for sale in one neighbourhood, prices in USD, each labelled with its condition_id.
        One search per condition, run in parallel, up to `pages` pages each (24 listings a page). Listings
        whose seller gave no condition are not returned: their condition would cost a page each.
        status_id (1 old, 2 new): only that building type. Without it old and new share each condition's
        pages (16 Dec 2026: in Mukhiani 128 of 201 ads fetched for an old flat were new buildings)."""
        params = {"deal_types": 1, "real_estate_types": 1, "cities": 1, "currency_id": 2,
                  "urbans": urban_id, "area_from": round(area_from), "area_to": round(area_to)}
        if status_id:
            params["statuses"] = status_id

        def one_condition(condition_id):
            found, seen = [], set()
            for page in range(1, pages + 1):
                query = {**params, "conditions": condition_id, "page": page}
                rows = _cached("search", json.dumps(query, sort_keys=True),
                               lambda: parse_search(self.get("/en/real-estate/", query)))
                new = [s for s in rows if s["id"] not in seen]
                for s in new:
                    s["condition_id"] = condition_id
                seen.update(s["id"] for s in new)
                found += new
                if len(rows) < 24 or not new:
                    break
            return found

        with ThreadPoolExecutor(len(CONDITIONS)) as pool:
            batches = list(pool.map(one_condition, CONDITIONS))
        merged = {}
        for batch in batches:
            for s in batch:
                merged.setdefault(s["id"], s)
        return list(merged.values())

    def listing(self, link_or_id):
        """One listing's full data, including condition_id. Cached: comparables repeat between estimates."""
        lid = listing_id(link_or_id)
        if lid not in self.listing_cache:
            self.listing_cache[lid] = _cached("listing", str(lid), lambda: parse_listing(self.get(f"/en/pr/{lid}/")))
        return self.listing_cache[lid]

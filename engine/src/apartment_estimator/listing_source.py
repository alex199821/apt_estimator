"""A flat to quote, in the form the tested pipeline takes (pipeline.run_one): from a listing link, or from an
upload of photos and a detailed description (the user, 16 Dec 2026: "either we provide a link or upload a whole
apartment listing, it should be only photos and detailed description").

    blind, answer = from_link("https://www.myhome.ge/...")       # myhome.ge or home.ss.ge
    blind, answer, missing = from_upload(text, photo_paths)       # missing: facts the price needs and the text lacks

blind: the flat's facts with every price, valuation, loan and contact removed (never the asking price: the quote is
facts only), its photos saved in data/photos/<key>/. answer: {"id", "url", "duplicate_listings", "bank": None}.
The conversion of a site's listing is the one scripts/build_bank_dataset.py made the test flats with (16 Dec 2026),
so a link is read the way the tested flats were.
"""
from concurrent.futures import ThreadPoolExecutor
import hashlib
import json
from pathlib import Path
import re
import shutil

import httpx

from apartment_estimator import myhome

DATA = Path(__file__).resolve().parents[2] / "data"
PHOTOS = DATA / "photos"
SS_SITE = "https://home.ss.ge"
TBILISI_SS = 95
UA = myhome.UA

KA_NAMES = {'საბურთალო': 'Saburtalo', 'მთაწმინდა': 'Mtatsminda', 'ვაკე-საბურთალო': 'Vake-Saburtalo', 'ძველი თბილისი': 'Old Tbilisi', 'თბილისი': 'Tbilisi',
            'დიდუბე-ჩუღურეთი': 'Didube-Chugureti', 'გლდანი-ნაძალადევი': 'Gldani-Nadzaladevi', 'ისანი-სამგორი': 'Isani-Samgori',
            'დიდი დიღომი': 'Didi digomi', 'დიდუბე': 'Didube', 'ისანი': 'Isani', 'გლდანი': 'Gldani', 'მუხიანი': 'Mukhiani',
            'ნავთლუღი': 'Navtlugi', 'ვაზისუბანი': 'Vazisubani',
            'ნაძალადევი': 'Nadzaladevi', 'ორთაჭალა': 'Ortachala', 'ვაჟა ფშაველას კვარტლები': 'Saburtalo', 'ფონიჭალა': 'Ponichala', 'სამგორი': 'Samgori', 'ვერა': 'Vera', 'სანზონა': 'Sanzona', 'ბაგები': 'Bagebi', 'ნუცუბიძის ფერდობი': 'Nutsubidze plateau', 'თემქა': 'Temqa', 'მესამე მასივი': 'Mesame masivi', 'სოფ. დიღომი': 'Sop. Dighomi',
            'ლისის ტბა': 'Lisi lake', 'ჩუღურეთი': 'Chugureti', 'ვაკე': 'Vake',
            'ივერთუბანი': 'Ivertuban', 'ვარკეთილი': 'Varketili', 'დიღმის მასივი': 'Digomi', 'სოლოლაკი': 'Sololaki', 'ელია': 'Elia', 'ვაშლიჯვარი': 'Vashlijvari'}
YES = {'Yes', 'yes', True, 'True'}
SS_FLAGS = ['airConditioning', 'balcony', 'basement', 'cableTelevision', 'drinkingWater', 'electricity', 'elevator',
            'fridge', 'furniture', 'garage', 'glazedWindows', 'heating', 'hotWater', 'internet', 'ironDoor',
            'lastFloor', 'naturalGas', 'securityAlarm', 'sewage', 'storage', 'telephone', 'tv', 'washingMachine',
            'water', 'wiFi', 'withPool', 'viewOnYard', 'viewOnStreet', 'withBuiltInKitchen']
REQUIRED = ("neighbourhood", "area_m2", "floor", "floors_total", "building")


class NotPriceable(Exception):
    """The link or upload cannot be quoted (not a Tbilisi flat for sale, deleted, a bot check, ...)."""


# ---------------------------------------------------------------- text helpers (as build_bank_dataset.py)

def rooms_from_url(u):
    m = re.search(r'(\d+)-otaxiani', u)
    return int(m.group(1)) if m else None


def desc(t):
    """Description as readable text: line breaks kept, tags removed."""
    t = re.sub(r'<br\s*/?>', '\n', t or '')
    t = re.sub(r'<[^>]+>', '', t).replace('&nbsp;', ' ').replace('&amp;', '&')
    t = re.sub(r'[ \t]+', ' ', t)
    return re.sub(r'\n\s*\n+', '\n', t).strip() or None


def is_georgian(t):
    return bool(t) and len(re.findall(r'[ა-ჰ]', t)) > len(re.findall(r'[A-Za-z]', t))


def num(v):
    try:
        return float(v) if '.' in str(v) else int(v)
    except (TypeError, ValueError):
        return None


def ceiling(v):
    """The sites give ceiling height in cm (240) or m (3.2)."""
    return None if not v else round(v / 100 if v > 10 else v, 2)


# The description with every price, valuation, loan and contact detail removed, so nothing that prices the flat can
# read the answer (or the asking price) from the text.
MONEY = (r'\$|₾|💲|💰|💵|usd|gel\b|dollar|დოლ|ლარ|\bლ\.|price|priced|cost|cheap|expensive|bargain|discount|'
         r'ფას|ღირ|იაფ|ძვირ|ფასდაკლ|თანხ|ბიუჯეტ|ჯდება')
VALUATION = (r'apprais|valu|evaluat|estimat|bank|livo|mortgage|loan|financ|installment|credit|'
             r'შეფას|ბანკ|ლივო|იპოთეკ|სესხ|განვადებ|თანადაფინანს|დაფინანს|კრედიტ')
SOFT = (r'\b(?:urgent(?:ly)?|hurry|for investment|investment|negotiable)\b|სასწრაფოდ|სასწრაფო|ინვესტიციისთვის|'
        r'საინვესტიციოდ|ინვესტიციისთვის|ინვესტიცია')
CONTACT = r'whats ?app|viber|telegram|\bcall\b|contact|phone|ტელ|კონტაქტ|დარეკ|დამიკავშირ|დაგვიკავშირ|მომწერ|მოგვწერ|ნომერ|agent|სააგენტო|აგენტ|მესაკუთრე|owner|rent|ქირა|გაქირავ|შემოსავ|yield'
DROP = re.compile('|'.join([MONEY, VALUATION, CONTACT]), re.I)
PHONE = re.compile(r'(?:\+?995[\s-]?)?\b5\d{2}[\s-]?\d{2,3}[\s-]?\d{2,3}[\s-]?\d{0,3}\b')
BIG_NUMBER = re.compile(r'(?<!\d)(?<!\d[.,])\d{1,3}(?:[ ,.]\d{3})+(?![.,]?\d)|(?<!\d)\d{5,}(?!\d)')
SPLIT = r'(?<=[.!?;])\s+|\s+[|•✔✅🔹🔸🔷🔶🔺📌📍🏢🏡📐🛏🛁🌿✨⭐🔥💥🚗🔑📈🛠🟩🏦📲📞]+\s*'


def _bad(p):
    return DROP.search(p) or PHONE.search(p) or BIG_NUMBER.search(p)


def blind_text(text):
    if not text:
        return None
    keep = []
    for line in text.split('\n'):
        good = []
        for part in re.split(SPLIT, line):
            part = re.sub(SOFT, '', part, flags=re.I).strip(' -–—:,')
            if not part:
                continue
            if _bad(part):  # keep the comma-separated pieces that are clean
                part = ', '.join(x.strip() for x in re.split(r',(?!\d{3})', part) if x.strip() and not _bad(x))
            if re.search(r'[A-Za-zა-ჰ]{2}', part or ''):
                good.append(part)
        if good:
            keep.append(' '.join(good))
    out = '\n'.join(re.sub(r'\s{2,}', ' ', k).strip(' ,') for k in keep if re.search(r'\w{2}', k))
    return out or None


# ---------------------------------------------------------------- the sites' listings -> one entry

def _empty_entry(i, url):
    return {
        'id': i, 'source': None, 'url': url, 'posted': None,
        'location': {'city': None, 'district': None, 'neighbourhood': None, 'address': None, 'street_id': None,
                     'lat': None, 'lng': None, 'metro': None},
        'apartment': {'area_m2': None, 'rooms': None, 'bedrooms': None, 'bathrooms': None,
                      'floor': None, 'floors_total': None, 'building': None, 'build_year': None,
                      'project_type': None, 'condition': None, 'ceiling_height_m': None,
                      'balconies': None, 'balcony_area_m2': None, 'loggia_area_m2': None, 'porch_area_m2': None,
                      'living_room': None, 'living_room_area_m2': None, 'storeroom': None, 'storeroom_area_m2': None,
                      'yard_area_m2': None, 'kitchen_area_m2': None, 'heating': None, 'hot_water': None,
                      'parking': None, 'material': None, 'doors_windows': None},
        'features': {}, 'amenities': [], 'description': {'en': None, 'ka': None}, 'seller_type': None, 'photos': [],
    }


def entry_myhome(s, url):
    """A myhome listing (myhome.parse_listing, with "page" from page_details and "comment_ka") as an entry."""
    e = _empty_entry(s['id'], url)
    L, A = e['location'], e['apartment']
    pg = s.get('page') or {}
    pp = pg.get('parameters', {})
    en, ka = desc(s.get('comment')), desc(s.get('comment_ka'))
    e.update(source='myhome.ge', posted=(s.get('created_at') or '')[:10] or None,
             photos=[im['large'] for im in s.get('images') or [] if im.get('large')],
             amenities=pg.get('amenities', []))
    e['description'] = {'en': None if is_georgian(en) else en, 'ka': ka or (en if is_georgian(en) else None)}
    L.update(city=s.get('city_name'), district=s.get('district_name'), neighbourhood=s.get('urban_name') or None,
             address=(s.get('address') or '').strip() or None, street_id=s.get('street_id'),
             lat=s.get('lat'), lng=s.get('lng'), metro=pp.get('Metro station') or pp.get('Metro'))
    status = pp.get('Status') or ''
    A.update(area_m2=s['area'], rooms=pg.get('rooms') or rooms_from_url(url), bedrooms=pg.get('bedrooms'),
             bathrooms=num(pp.get('Bathrooms')) or pp.get('Bathrooms'),
             floor=s['floor'], floors_total=s['total_floors'],
             building='old' if 'Old' in status or 'dzveli' in url else 'new' if status or 'axali' in url else None,
             build_year=pp.get('Construction year') or s.get('build_year'),
             project_type=pp.get('Type of project'), condition=pp.get('Condition') or s.get('condition'),
             ceiling_height_m=ceiling(s.get('height') or num(re.sub(r'[^\d.]', '', pp.get('Ceiling height', '')))),
             balconies=s.get('balconies'), balcony_area_m2=s.get('balcony_area'), loggia_area_m2=s.get('loggia_area'),
             porch_area_m2=s.get('porch_area'), living_room=s.get('living_room_type'),
             living_room_area_m2=s.get('living_room_area'), storeroom=pp.get('Storage type'),
             storeroom_area_m2=s.get('storeroom_area'), yard_area_m2=s.get('yard_area'),
             heating=pp.get('Heating'), hot_water=pp.get('Hot water') or s.get('hot_water_type'),
             parking=pp.get('Parking'), material=pp.get('Construction material') or pp.get('Building material'),
             doors_windows=s.get('door_window_type'))
    used = {'Status', 'Condition', 'Type of project', 'Bathrooms', 'Construction year', 'Heating', 'Hot water',
            'Parking', 'Building material', 'Construction material', 'Ceiling height', 'Storage type', 'Metro station', 'Metro'}
    e['features'] = {k: (v in YES) if v in YES or v in ('No', 'no') else v for k, v in pp.items() if k not in used}
    ut = s.get('user_type') or {}
    e['seller_type'] = 'owner' if s.get('is_owner') else ut.get('type')
    return e


def entry_ss(s, url):
    """An ss.ge ad (its page's applicationData) as an entry."""
    e = _empty_entry(int(s['applicationId']), url)
    L, A = e['location'], e['apartment']
    ad, d = s.get('address') or {}, s.get('description') or {}
    e.update(source='ss.ge', posted=(s.get('orderDate') or '')[:10] or None,
             photos=[im['fileName'] for im in sorted(s.get('appImages') or [], key=lambda x: x.get('orderNo', 0))])
    e['description'] = {'en': desc(d.get('en')), 'ka': desc(d.get('ka'))}
    L.update(city=KA_NAMES.get(ad.get('cityTitle'), ad.get('cityTitle')),
             district=KA_NAMES.get(ad.get('districtTitle'), ad.get('districtTitle')),
             neighbourhood=KA_NAMES.get(ad.get('subdistrictTitle'), ad.get('subdistrictTitle')),
             address=' '.join(x for x in [ad.get('streetTitle'), ad.get('streetNumber')] if x and x != '0') or None,
             lat=num(s.get('locationLatitude') or s.get('streetLocationLatitude')),
             lng=num(s.get('locationLongitude') or s.get('streetLocationLongitude')),
             metro=', '.join(m.get('title', '') for m in s.get('nearbySubwayStations') or []) or None)
    A.update(area_m2=num(s.get('totalArea')), rooms=num(s.get('rooms')), bedrooms=num(s.get('bedrooms')),
             bathrooms=num(s.get('toilet')), floor=num(s.get('floor')), floors_total=num(s.get('floors')),
             building='old' if 'ძველი' in (s.get('realEstateStatus') or '') else 'new',
             project_type=s.get('project'), condition=s.get('state'),
             kitchen_area_m2=num(s.get('kitchenArea')), yard_area_m2=num(s.get('areaOfYard')),
             balconies=1 if s.get('balcony') else None)
    e['features'] = {k: True for k in SS_FLAGS if s.get(k)}
    e['seller_type'] = (s.get('userEntityType') or '').lower() or None
    return e


def to_blind(e, key):
    """The pipeline's facts: no price, link, site ID or contact; the description cleaned."""
    return {'key': key, 'posted': e['posted'], 'location': e['location'], 'apartment': e['apartment'],
            'features': e['features'], 'amenities': e['amenities'],
            'description': {k: blind_text(v) for k, v in e['description'].items()},
            'seller_type': e['seller_type'], 'photos': e['photos'], 'notes': None}


# ---------------------------------------------------------------- reading a link

def _section(html, title, next_titles):
    i = html.find('>' + title + '<')
    if i < 0:
        return ''
    ends = [j for j in (html.find('>' + t + '<', i + 1) for t in next_titles) if j > 0]
    return html[i:min(ends) if ends else i + 40000]


def _text(fragment):
    return re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', ' ', fragment)).replace('&gt;', '>').replace('&lt;', '<').replace('&amp;', '&').strip()


def page_details(html):
    """What a myhome page shows only as text: rooms, bedrooms, the "Addition parameters" table, furniture
    (as scripts/fetch_page_details.py read the test flats)."""
    html = re.sub(r'<svg.*?</svg>|<script.*?</script>|<style.*?</style>', '', html, flags=re.S)
    out = {}
    cut = html.find('>Short description<')
    head = [t.strip() for t in re.split(r'<[^>]+>', html[:cut if cut > 0 else 30000]) if t.strip()]
    for label, key in (('Rooms', 'rooms'), ('Bedroom', 'bedrooms')):
        if label in head:
            k = head.index(label)
            if head[k - 1].isdigit():
                out[key] = int(head[k - 1])
    params = _section(html, 'Addition parameters', ['Furniture', 'Value scale', 'Location'])
    out['parameters'] = {_text(m.group(1)): _text(m.group(2)) for m in re.finditer(
        r'<span class="line-clamp-1[^"]*text-secondary-100">(.*?)</span>\s*<div class="hidden[^"]*md:block">(.*?)</div>', params, re.S)}
    furn = _section(html, 'Furniture', ['Value scale', 'Location', 'Similar'])
    out['amenities'] = [_text(m.group(1)) for m in re.finditer(
        r'<span class="line-clamp-1[^"]*text-secondary-100">(.*?)</span>', furn, re.S)]
    return out


def read_myhome(number, client=None):
    c = client or myhome.Client()
    page = c.get(f'/en/pr/{number}/')
    s = myhome.parse_listing(page)
    s['page'] = page_details(page)
    try:
        s['comment_ka'] = myhome.parse_listing(c.get(f'/ka/pr/{number}/')).get('comment')
    except Exception:
        s['comment_ka'] = None
    return s


NEXT_DATA = re.compile(r'<script id="__NEXT_DATA__"[^>]*>(.*?)</script>', re.S)


def read_ss(number, http=None):
    http = http or httpx.Client(headers={"User-Agent": UA}, timeout=45, follow_redirects=True)
    r = http.get(f"{SS_SITE}/ka/udzravi-qoneba/{number}")
    if r.status_code in (404, 410):
        raise NotPriceable("The ss.ge ad is deleted or inactive.")
    r.raise_for_status()
    found = NEXT_DATA.search(r.text)
    try:
        ad = json.loads(found.group(1))["props"]["pageProps"]["applicationData"]
    except Exception as e:
        raise NotPriceable("The ss.ge page has no ad data (deleted, or a bot check).") from e
    if int(ad.get("applicationId") or 0) != int(number):
        raise NotPriceable("The ss.ge ad is deleted or inactive.")
    if (ad.get("address") or {}).get("cityId") != TBILISI_SS:
        raise NotPriceable("Only Tbilisi flats can be priced.")
    return ad


def save_photos(key, urls):
    """The listing's photos into data/photos/<key>/ (01.webp, 02.webp, ...), as scripts/download_photos.py did for
    the test flats. Returns how many are there."""
    folder = PHOTOS / key

    def one(job):
        n, url = job
        path = folder / f"{n:02d}{Path(url.split('?')[0]).suffix.lower() or '.jpg'}"
        if path.exists() and path.stat().st_size:
            return True
        try:
            r = httpx.get(url, timeout=30, follow_redirects=True)
            r.raise_for_status()
        except Exception:
            return False
        folder.mkdir(parents=True, exist_ok=True)
        tmp = path.with_suffix(".part")
        tmp.write_bytes(r.content)
        tmp.replace(path)
        return True
    with ThreadPoolExecutor(8) as pool:
        return sum(pool.map(one, enumerate(urls, 1)))


def from_link(url):
    """(blind, answer) for a myhome.ge or home.ss.ge listing link."""
    url = url.strip()
    if "myhome.ge" in url:
        number = myhome.listing_id(url)
        e = entry_myhome(read_myhome(number), url)
        key = f"q_myhome_{number}"
    elif "ss.ge" in url:
        found = re.findall(r"\d{6,}", url)
        if not found:
            raise NotPriceable("No ad number in the ss.ge link.")
        number = int(found[-1])
        e = entry_ss(read_ss(number), url)
        key = f"q_ss_{number}"
    else:
        raise NotPriceable("Only myhome.ge and home.ss.ge links can be read.")
    if (e['location']['city'] or 'Tbilisi') != 'Tbilisi':
        raise NotPriceable("Only Tbilisi flats can be priced.")
    save_photos(key, e['photos'])
    return to_blind(e, key), {"id": e['id'], "url": url, "duplicate_listings": [], "bank": None}


# ---------------------------------------------------------------- an upload: photos and a description

IMAGE_TYPES = {".jpg", ".jpeg", ".png", ".webp"}


def district_of(urban_id):
    """The district myhome files a neighbourhood under, from the local copy of the market."""
    from apartment_estimator import nearby
    _, by_street = nearby._copy(str(nearby.COPY), nearby.COPY.stat().st_mtime) if nearby.COPY.exists() else (None, {})
    for k, rows in (by_street or {}).items():
        if k.startswith(f"{urban_id}:"):
            for x in rows:
                if x.get("district_name"):
                    return x["district_name"]
    return None


def from_upload(description, photo_paths, model=None):
    """(blind, answer, missing) for an upload: the description is read for the facts the site's fields would give
    (listing_facts.read, the reader of the tests) and for the street (pipeline's description facts read it later
    as well); missing lists the facts the price needs that the text does not state: quote only when it is empty."""
    from apartment_estimator import listing_facts
    text = (description or "").strip()
    if not text:
        raise NotPriceable("The description is empty.")
    key = "q_upload_" + hashlib.sha1(text.encode()).hexdigest()[:12]
    stated = listing_facts.read([(key, text)], model=model)[key]
    e = _empty_entry(None, None)
    e['source'] = 'upload'
    urban = (stated.get('neighbourhood') or '').strip().lower() or None
    urban_id = myhome.URBAN_IDS.get(urban) if urban else None
    e['location'].update(city='Tbilisi', neighbourhood=urban.title() if urban else None,
                         district=district_of(urban_id) if urban_id else None)
    e['apartment'].update(area_m2=stated.get('area'), floor=stated.get('floor'), floors_total=stated.get('total_floors'),
                          building=stated.get('building'), rooms=stated.get('rooms'), bedrooms=stated.get('bedrooms'))
    e['description'] = {'en': None if is_georgian(text) else text, 'ka': text if is_georgian(text) else None}
    folder = PHOTOS / key
    folder.mkdir(parents=True, exist_ok=True)
    n = 0
    for p in photo_paths or []:
        p = Path(p)
        if p.suffix.lower() in IMAGE_TYPES and p.is_file():
            n += 1
            shutil.copyfile(p, folder / f"{n:02d}{p.suffix.lower()}")
    blind = to_blind(e, key)
    missing = [f for f in REQUIRED if not (blind['location'] if f == 'neighbourhood' else blind['apartment']).get(f)]
    if not n:
        missing.append("photos")
    # No listing of its own: a negative id from its text, so the pipeline's saved readings (kept by listing id) never mix
    # two uploads, and no real listing has it
    own = -int(hashlib.sha1(text.encode()).hexdigest()[:8], 16)
    return blind, {"id": own, "url": None, "duplicate_listings": [], "bank": None}, missing


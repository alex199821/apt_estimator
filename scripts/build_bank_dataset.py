# Rebuilds data/bank_valuations.json in one detailed format from the cached listings
# (data/listings_raw*.json) and the hand-checked figures in bank_figures.py.
# Run: uv run python scripts/build_bank_dataset.py
import json, re, sys
import os
sys.path.insert(0, os.path.dirname(__file__))
from bank_figures import B, HOLDOUT, HOLDOUT_WEAK, NOTES, REMOVED

ROOT = os.path.join(os.path.dirname(__file__), '..', 'data') + '/'
raw = json.load(open(ROOT + 'listings_raw.json'))
ss = json.load(open(ROOT + 'listings_raw_ss.json'))
f = json.load(open(ROOT + 'bank_valuations.json'))
KA_NAMES = {'საბურთალო': 'Saburtalo', 'მთაწმინდა': 'Mtatsminda', 'ვაკე-საბურთალო': 'Vake-Saburtalo', 'ძველი თბილისი': 'Old Tbilisi', 'თბილისი': 'Tbilisi',
            'დიდუბე-ჩუღურეთი': 'Didube-Chugureti', 'გლდანი-ნაძალადევი': 'Gldani-Nadzaladevi', 'ისანი-სამგორი': 'Isani-Samgori',
            'დიდი დიღომი': 'Didi digomi', 'დიდუბე': 'Didube', 'ისანი': 'Isani', 'გლდანი': 'Gldani', 'მუხიანი': 'Mukhiani',
            'ნავთლუღი': 'Navtlugi', 'ვაზისუბანი': 'Vazisubani',
            'ნაძალადევი': 'Nadzaladevi', 'ორთაჭალა': 'Ortachala', 'ვაჟა ფშაველას კვარტლები': 'Saburtalo', 'ფონიჭალა': 'Ponichala', 'სამგორი': 'Samgori', 'ვერა': 'Vera', 'სანზონა': 'Sanzona', 'ბაგები': 'Bagebi', 'ნუცუბიძის ფერდობი': 'Nutsubidze plateau', 'თემქა': 'Temqa', 'მესამე მასივი': 'Mesame masivi', 'სოფ. დიღომი': 'Sop. Dighomi',
            'ლისის ტბა': 'Lisi lake', 'ჩუღურეთი': 'Chugureti', 'ვაკე': 'Vake',
            'ივერთუბანი': 'Ivertuban', 'ვარკეთილი': 'Varketili', 'დიღმის მასივი': 'Digomi', 'სოლოლაკი': 'Sololaki', 'ელია': 'Elia', 'ვაშლიჯვარი': 'Vashlijvari'}
KEY = r'შეფას|ბანკ|ლივო|livo|apprais|valu|bank|evaluat'


def clean(t):
    return re.sub(r'\s+', ' ', re.sub(r'<br\s*/?>|<[^>]+>', '\n', t or '')).strip()


def quote(texts, figure, per_m2=None):
    # A short window around where the listing states the figure (or, failing that, the valuation phrase).
    for t in texts:
        t = clean(t).replace('\n', ' ')
        if not t:
            continue
        pats = []
        if per_m2:
            pats.append(per_m2)
        if figure:
            k, r = divmod(int(figure), 1000)
            pats.append(rf'{k}[\s,.]?{r:03d}' if r else rf'(?<!\d){k}(?:[\s,.]?000|\s?(?:ათას|thousand))?(?!\d)')
        for pat in pats:
            for m in re.finditer(pat, t):
                ctx = t[max(0, m.start() - 90):m.end() + 25]
                if re.search(KEY, ctx, re.I):
                    b = m.start() - max(0, m.start() - 90)
                    a = max(ctx.rfind('. ', 0, b), ctx.rfind('! ', 0, b), ctx.rfind('  ', 0, b))
                    return ('…' if a < 0 and m.start() > 90 else '') + ctx[a + 2 if a >= 0 else 0:].strip()
    for t in texts:
        t = clean(t).replace('\n', ' ')
        m = re.search(KEY, t or '', re.I)
        if m:
            a = max(t.rfind('. ', 0, m.start()), t.rfind('! ', 0, m.start()), t.rfind('  ', 0, m.start()), m.start() - 80, -2)
            e = min([x for x in (t.find('. ', m.end()), t.find('! ', m.end())) if x >= 0] + [m.end() + 80])
            return t[a + 2 if a >= 0 else 0:e + 1].strip()
    return None


def rooms_from_url(u):
    m = re.search(r'(\d+)-otaxiani', u)
    return int(m.group(1)) if m else None


def desc(t):
    # Description as readable text: line breaks kept, tags removed.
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


# --- Blind descriptions: the apartment's facts with every price, valuation, loan and contact detail removed,
# so a model estimating the value cannot read the answer from the text.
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


def bad(p):
    return DROP.search(p) or PHONE.search(p) or BIG_NUMBER.search(p)


def blind(text):
    if not text:
        return None
    keep = []
    for line in text.split('\n'):
        good = []
        for part in re.split(SPLIT, line):
            part = re.sub(SOFT, '', part, flags=re.I).strip(' -–—:,')
            if not part:
                continue
            if bad(part):  # keep the comma-separated pieces that are clean
                part = ', '.join(x.strip() for x in re.split(r',(?!\d{3})', part) if x.strip() and not bad(x))
            if re.search(r'[A-Za-zა-ჰ]{2}', part or ''):
                good.append(part)
        if good:
            keep.append(' '.join(good))
    out = '\n'.join(re.sub(r'\s{2,}', ' ', k).strip(' ,') for k in keep if re.search(r'\w{2}', k))
    return out or None


def ceiling(v):
    # The sites give ceiling height in cm (240) or m (3.2).
    return None if not v else round(v / 100 if v > 10 else v, 2)


YES = {'Yes', 'yes', True, 'True'}
# The original test cases have no listing of their own (sab) or are already covered by one.
TEST_CASES = {None: dict(neighbourhood='Nutsubidze plateau', district='Vake-Saburtalo', area_m2=80, floor=5,
                         floors_total=5, building='old', bank_usd=105000,
                         notes="Original test case 'sab' in tests/test_estimate.py; listing link unknown.")}
TEST_NOTES = {26156569: "Original test case 'chu' in tests/test_estimate.py.",
              25772861: "Original test case 'vake' in tests/test_estimate.py."}

# Flats from the old ads (keys new_NNN, put together from two batches on 15 Dec 2026) are carried over as they are: their
# list (holdout) and figure were set when they were checked, not in bank_figures.py
OLD_ADS = [a for a in f['apartments'] if str(a.get('blind_key') or '').startswith('new_')]
out = []
for a in [a for a in f['apartments'] if a not in OLD_ADS]:
    u = a.get('url') or ''
    ids = re.findall(r'\d{6,}', u)
    i = ids[-1] if ids else None
    e = {
        'id': int(i) if i else None, 'source': None, 'url': u or None,
        'added': a.get('added'), 'posted': None, 'updated': None,
        'location': {'city': None, 'district': None, 'neighbourhood': None, 'address': None, 'street_id': None,
                     'lat': None, 'lng': None, 'metro': None},
        'apartment': {'area_m2': None, 'rooms': None, 'bedrooms': None, 'bathrooms': None,
                      'floor': None, 'floors_total': None, 'building': None, 'build_year': None,
                      'project_type': None, 'condition': None, 'ceiling_height_m': None,
                      'balconies': None, 'balcony_area_m2': None, 'loggia_area_m2': None, 'porch_area_m2': None,
                      'living_room': None, 'living_room_area_m2': None, 'storeroom': None, 'storeroom_area_m2': None,
                      'yard_area_m2': None, 'kitchen_area_m2': None, 'heating': None, 'hot_water': None,
                      'parking': None, 'material': None, 'doors_windows': None},
        'features': {}, 'amenities': [],
        'price': {'usd': None, 'usd_m2': None, 'gel': None, 'negotiable': None},
        'bank': {'usd': None, 'usd_m2': None, 'name': None, 'basis': None, 'quote': None, 'price_vs_bank': None},
        'description': {'en': None, 'ka': None},
        'description_blind': {'en': None, 'ka': None},
        'listing': {'seller_type': None, 'views': None, 'cadastral_code': None, 'video': None},
        'duplicate_listings': a.get('duplicate_listings', []),
        'notes': (TEST_NOTES.get(int(i)) or NOTES.get(i)) if i else None,
        'photos': [],
    }
    L, A, P, texts = e['location'], e['apartment'], e['price'], []
    if i and 'myhome' in u:
        s = raw[i]; pg = s.get('page') or {}; pp = pg.get('parameters', {})
        en, ka = desc(s.get('comment')), desc(s.get('comment_ka'))
        e.update(source='myhome.ge', posted=s['created_at'][:10], updated=(s.get('last_updated') or '')[:10] or None,
                 photos=[im['large'] for im in s.get('images') or [] if im.get('large')],
                 amenities=pg.get('amenities', []))
        e['description'] = {'en': None if is_georgian(en) else en, 'ka': ka or (en if is_georgian(en) else None)}
        L.update(city=s['city_name'], district=s.get('district_name'), neighbourhood=s.get('urban_name') or None,
                 address=(s.get('address') or '').strip() or None, street_id=s.get('street_id'),
                 lat=s.get('lat'), lng=s.get('lng'),
                 metro=pp.get('Metro station') or pp.get('Metro'))
        status = pp.get('Status') or ''
        A.update(area_m2=s['area'], rooms=pg.get('rooms') or rooms_from_url(u), bedrooms=pg.get('bedrooms'),
                 bathrooms=num(pp.get('Bathrooms')) or pp.get('Bathrooms'),
                 floor=s['floor'], floors_total=s['total_floors'],
                 building='old' if 'Old' in status or 'dzveli' in u else 'new' if status or 'axali' in u else None,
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
        pr = s.get('price') or {}
        P.update(usd=pr.get('2', {}).get('price_total') or s['total_price'], gel=pr.get('1', {}).get('price_total'),
                 negotiable=bool(s.get('price_negotiable')))
        ut = s.get('user_type') or {}
        e['listing'] = {'seller_type': 'owner' if s.get('is_owner') else ut.get('type'), 'views': s.get('views'),
                        'cadastral_code': s.get('rs_code'), 'video': s.get('youtube_link')}
        texts = [s.get('comment'), s.get('comment_ka')]
    elif i and 'ss.ge' in u:
        s = ss[i]; ad = s['address']; d = s['description']
        e.update(source='ss.ge', posted=s['orderDate'][:10],
                 photos=[im['fileName'] for im in sorted(s.get('appImages') or [], key=lambda x: x.get('orderNo', 0))])
        e['description'] = {'en': desc(d.get('en')), 'ka': desc(d.get('ka'))}
        L.update(city=KA_NAMES.get(ad.get('cityTitle'), ad.get('cityTitle')),
                 district=KA_NAMES.get(ad.get('districtTitle'), ad.get('districtTitle')),
                 neighbourhood=KA_NAMES.get(ad.get('subdistrictTitle'), ad.get('subdistrictTitle')),
                 address=' '.join(x for x in [ad.get('streetTitle'), ad.get('streetNumber')] if x and x != '0') or None,
                 lat=num(s.get('locationLatitude') or s.get('streetLocationLatitude')),
                 lng=num(s.get('locationLongitude') or s.get('streetLocationLongitude')),
                 metro=', '.join(m.get('title', '') for m in s.get('nearbySubwayStations') or []) or None)
        A.update(area_m2=num(s['totalArea']), rooms=num(s['rooms']), bedrooms=num(s.get('bedrooms')),
                 bathrooms=num(s.get('toilet')), floor=num(s['floor']), floors_total=num(s['floors']),
                 building='old' if 'ძველი' in (s.get('realEstateStatus') or '') else 'new',
                 project_type=s.get('project'), condition=s.get('state'),
                 kitchen_area_m2=num(s.get('kitchenArea')), yard_area_m2=num(s.get('areaOfYard')),
                 balconies=1 if s.get('balcony') else None)
        flags = ['airConditioning', 'balcony', 'basement', 'cableTelevision', 'drinkingWater', 'electricity', 'elevator',
                 'fridge', 'furniture', 'garage', 'glazedWindows', 'heating', 'hotWater', 'internet', 'ironDoor',
                 'lastFloor', 'naturalGas', 'securityAlarm', 'sewage', 'storage', 'telephone', 'tv', 'washingMachine',
                 'water', 'wiFi', 'withPool', 'viewOnYard', 'viewOnStreet', 'withBuiltInKitchen']
        e['features'] = {k: True for k in flags if s.get(k)}
        P.update(usd=s['price']['priceUsd'], gel=s['price'].get('priceGeo'))
        e['listing'] = {'seller_type': (s.get('userEntityType') or '').lower() or None, 'views': num(s.get('viewCount')),
                        'cadastral_code': s.get('cadastralCode'), 'video': s.get('applicationVideoLink')}
        texts = [d.get('en'), d.get('ka')]
    else:
        t = TEST_CASES[None]
        e['source'] = 'test case'; e['notes'] = t['notes']
        L.update(city='Tbilisi', district=t['district'], neighbourhood=t['neighbourhood'])
        A.update(area_m2=t['area_m2'], floor=t['floor'], floors_total=t['floors_total'], building=t['building'])

    fig = B.get(i)
    bank = e['bank']
    if fig:
        val, name, basis = fig
        if basis == 'price = appraisal' and val is None:
            val = P['usd']
        if isinstance(val, str):  # "1500/m2"
            val = round(float(val.split('/')[0]) * A['area_m2'])
        bank.update(usd=val, name=name, basis=basis)
    elif not i:
        bank.update(usd=TEST_CASES[None]['bank_usd'], basis='test case')
    bank['quote'] = quote(texts, bank['usd'] if (fig and fig[2] != 'price = appraisal') else None,
                          fig[0].split('/')[0] if fig and isinstance(fig[0], str) else None)
    if A['area_m2']:
        if P['usd']: P['usd_m2'] = round(P['usd'] / A['area_m2'])
        if bank['usd']: bank['usd_m2'] = round(bank['usd'] / A['area_m2'])
    if P['usd'] and bank['usd']:
        bank['price_vs_bank'] = f"{(P['usd'] / bank['usd'] - 1) * 100:+.0f}%"
    e['description_blind'] = {k: blind(v) for k, v in e['description'].items()}
    if (L['city'] and L['city'] != 'Tbilisi') or L['neighbourhood'] == 'Tabakhmela':
        e['notes'] = 'Outside Tbilisi: the estimator cannot price it.'
    if str(e['id']) in REMOVED:
        e['notes'] = 'Removed from the test: ' + REMOVED[str(e['id'])]
    if str(e['id']) in HOLDOUT:
        e['holdout'] = True  # answers file only: the blind file never says which apartments are the holdout
    if str(e['id']) in HOLDOUT_WEAK:
        e['holdout_weak'] = HOLDOUT_WEAK[str(e['id'])]
    out.append(e)

missing = [e['id'] for e in out if not e['bank']['usd']]
print('entries', len(out), 'without bank figure:', missing)
f['_about'] = ("Apartments with a real bank valuation, used to check the estimator. One entry per apartment; "
               "relistings of the same apartment are in duplicate_listings. bank.basis: stated = figure written in "
               "the listing; price = appraisal = listing says it is priced at the bank appraisal; per m2 x area = "
               "appraisal given per m2; given by user = figure you supplied. bank.quote is where it is stated. "
               "description.en is the site's English version, description.ka the Georgian original.")
f['apartments'] = out
# Neutral keys, in the order apartments were added, so the AI cannot look a listing up by its site ID.
for n, e in enumerate(out, 1):
    e['blind_key'] = f'apt_{n:03d}'
    # The tuned list (the user, 15 Dec 2026): apt_001-apt_120 outside the locked list, the flats the estimator was
    # tuned on, so their scores flatter it. Kept apart from the learning list; the blind file never says which.
    if n <= 120 and not e.get('holdout'):
        e['tuned'] = True
out += OLD_ADS
json.dump(f, open(ROOT + 'bank_valuations.json', 'w'), ensure_ascii=False, indent=2)

# The blind file: apartment facts only. No price, bank figure, listing link, site ID, cadastral code,
# views or relistings; descriptions are the cleaned ones. Answers stay in bank_valuations.json under blind_key.
blind_out = []
for e in out:
    blind_out.append({
        'key': e['blind_key'], 'posted': e['posted'],
        'location': e['location'], 'apartment': e['apartment'],
        'features': e['features'], 'amenities': e['amenities'],
        'description': e['description_blind'],
        'seller_type': e['listing']['seller_type'],
        'photos': e['photos'],
        'notes': ('Outside Tbilisi.' if e['notes'] and e['notes'].startswith('Outside') else
                  'Removed from the test.' if e['notes'] and e['notes'].startswith('Removed') else None),
    })
json.dump({'_about': ("Apartments for value estimation, with every price, bank appraisal, loan and contact detail "
                      "removed. Estimate each apartment's bank-appraisal value in USD. Keys match blind_key in "
                      "bank_valuations.json, which holds the answers."),
           'apartments': blind_out},
          open(ROOT + 'apartments_blind.json', 'w'), ensure_ascii=False, indent=2)
print('blind file', len(blind_out))

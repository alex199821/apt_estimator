# Checks a myhome.ge link for duplicates, caches it and appends it to data/bank_valuations.json.
# Run: uv run python scripts/add_listing.py <url>   (then add its figure to bank_figures.py and rebuild)
import json, re, sys, math
from apartment_estimator.myhome import Client, parse_listing
url = sys.argv[1]; i = re.findall(r'\d{6,}', url)[-1]
path = 'data/bank_valuations.json'; f = json.load(open(path)); raw = json.load(open('data/listings_raw.json'))
known = {}
for a in f['apartments']:
    ids = re.findall(r'\d{6,}', a.get('url') or '')
    if ids:
        known[ids[-1]] = ids[-1]
        for d in a.get('duplicate_listings', []): known[str(d)] = ids[-1]
if i in known: print('ALREADY', i, '-> original', known[i]); sys.exit()
s = parse_listing(Client().get(f'/en/pr/{i}/')); raw[i] = s
print('NEW', i, s['city_name'], s['urban_name'], s['address'], s['area'], f"{s['floor']}/{s['total_floors']}", s['total_price'], s['created_at'][:10])
c = re.sub(r'<[^>]+>|\s+', ' ', s.get('comment') or '')
print('valuation text:', ' / '.join(h.strip()[:150] for h in re.findall(r'[^.]*(?:apprais|valu|bank|livo|evaluat)[^.]*', c, re.I)) or '(none)')
def nums(x):
    c = re.sub(r'<[^>]+>', ' ', x.get('comment') or '')
    return {int(n.replace(',', '').replace(' ', '')) for n in re.findall(r'\d{2,3}[ ,]\d{3}', c)} - {x.get('total_price')}
raw_all = dict(raw)
match = []
for j in set(known) | set(known.values()):
    t = raw.get(j)
    if not t or j == i: continue
    dist = math.hypot((t['lat']-s['lat'])*111000, (t['lng']-s['lng'])*83000) if t.get('lat') and s.get('lat') else 9e9
    if abs(t['area']-s['area']) <= 3 and (t['floor'], t['total_floors']) == (s['floor'], s['total_floors']) and (dist < 300 or t.get('street_id') == s.get('street_id') or nums(t) & nums(s)):
        match.append((j, t['address'], t['area'], t['total_price'], t['created_at'][:10]))
print('possible same apartment:', match or 'none')
json.dump(raw, open('data/listings_raw.json', 'w'), ensure_ascii=False)
if not match:
    f['apartments'].append({'url': url, 'added': __import__('datetime').date.today().isoformat()})
    json.dump(f, open(path, 'w'), ensure_ascii=False, indent=2)
    print('SAVED, total', len(f['apartments']))
else:
    print('NOT SAVED (possible duplicate)')

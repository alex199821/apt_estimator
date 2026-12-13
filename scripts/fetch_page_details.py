# Reads the rendered myhome.ge listing pages for what the page JSON gives only as numeric IDs:
# rooms, bedrooms, the "Addition parameters" table (status, condition, project type, bathrooms,
# heating, parking, ...) and the furniture/amenities list. Stores them in data/listings_raw.json.
# Run: uv run python scripts/fetch_page_details.py
import gzip, json, os, re, sys
from apartment_estimator.myhome import Client

ROOT = os.path.join(os.path.dirname(__file__), '..', 'data')
PAGES = os.path.join(ROOT, 'pages')  # saved English listing pages, so they can be re-read without fetching
os.makedirs(PAGES, exist_ok=True)


def tokens(html):
    html = re.sub(r'<svg.*?</svg>|<script.*?</script>|<style.*?</style>', '', html, flags=re.S)
    return [t.strip() for t in re.split(r'<[^>]+>', html) if t.strip()]


def section(html, title, next_titles):
    i = html.find('>' + title + '<')
    if i < 0:
        return ''
    ends = [j for j in (html.find('>' + t + '<', i + 1) for t in next_titles) if j > 0]
    return html[i:min(ends) if ends else i + 40000]


def text(fragment):
    return re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', ' ', fragment)).replace('&gt;', '>').replace('&lt;', '<').replace('&amp;', '&').strip()


def parse(html):
    html = re.sub(r'<svg.*?</svg>|<script.*?</script>|<style.*?</style>', '', html, flags=re.S)
    out = {}
    cut = html.find('>Short description<')
    head = [t.strip() for t in re.split(r'<[^>]+>', html[:cut if cut > 0 else 30000]) if t.strip()]
    for label, key in (('Rooms', 'rooms'), ('Bedroom', 'bedrooms')):
        if label in head:
            k = head.index(label)
            if head[k - 1].isdigit():
                out[key] = int(head[k - 1])
    # Each row: <span ... text-secondary-100>LABEL</span><div class="hidden ... md:block">VALUE</div>
    params = section(html, 'Addition parameters', ['Furniture', 'Value scale', 'Location'])
    out['parameters'] = {text(m.group(1)): text(m.group(2)) for m in re.finditer(
        r'<span class="line-clamp-1[^"]*text-secondary-100">(.*?)</span>\s*<div class="hidden[^"]*md:block">(.*?)</div>', params, re.S)}
    furn = section(html, 'Furniture', ['Value scale', 'Location', 'Similar'])
    out['amenities'] = [text(m.group(1)) for m in re.finditer(
        r'<span class="line-clamp-1[^"]*text-secondary-100">(.*?)</span>', furn, re.S)]
    return out


if __name__ == '__main__':
    path = os.path.join(ROOT, 'listings_raw.json')
    raw = json.load(open(path))
    wanted = sys.argv[1:] or [i for i, s in raw.items() if 'page' not in s]
    c = Client()
    for i in wanted:
        try:
            html = c.get(f'/en/pr/{i}/')
            with gzip.open(os.path.join(PAGES, f'{i}.html.gz'), 'wt') as g:
                g.write(html)
            raw[i]['page'] = parse(html)
        except Exception as e:
            print('failed', i, e)
            continue
        print(i, raw[i]['page'].get('bedrooms'), len(raw[i]['page']['parameters']), len(raw[i]['page']['amenities']), flush=True)
    json.dump(raw, open(path, 'w'), ensure_ascii=False)

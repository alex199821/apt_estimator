"""A form for one apartment: you type its facts, the page gives the quote and asks what would firm it up.

Run: uv run python -m apartment_estimator.web   ->   http://localhost:8765

No AI model: the form replaces the agent's questions, and code does every calculation (tools.estimate_price, the
same tool the agent calls). A myhome.ge link can fill the form first (plain code, no photo check): the site's
condition label is often wrong, so check it. The asking price is shown for comparison only, never priced from.
Each quote is kept in data/form_quotes.jsonl (the facts typed, the quote and, when given, the bank's figure).
"""
from datetime import date, datetime
import difflib
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
from pathlib import Path
from urllib.parse import parse_qs, urlparse

from apartment_estimator import complexes, myhome, streets
from apartment_estimator.estimate import CATEGORY_LEVEL
from apartment_estimator.tools import CONDITION_NAMES, client, estimate_price

PORT = 8765
QUOTES = Path(__file__).resolve().parents[2] / "data" / "form_quotes.jsonl"

# The renovation categories 0-6 (photos.CATEGORIES) and the unfinished levels, as the form offers them
CONDITIONS = [
    ("0", "0. Structural damage: deep cracks, sagging floors, a failing roof"),
    ("1", "1. Unlivable: everything must be redone before moving in"),
    ("2", "2. Old but livable: not renovated, or so long ago that it shows everywhere"),
    ("3", "3. Renovated, but with economy materials, bad taste or faults in several rooms"),
    ("4", "4. Standard: ordinary materials, in good order"),
    ("5", "5. Good quality: looks good and well made as a whole, modern or restored classic"),
    ("6", "6. Wow: one clear design idea through the whole flat, or expensive materials"),
    ("in_progress", "Renovation in progress: not finished"),
    ("white_frame", "White or green frame: plastered, wiring and screed, no finish"),
    ("black_frame", "Black frame: bare walls"),
]
# myhome's condition label -> the closest one (the label is often wrong: the form says so)
SITE_CONDITION = {1: "5", 2: "2", 3: "in_progress", 4: "1", 5: "white_frame",
                  6: "black_frame", 7: "white_frame"}
FIRST_FLOORS = [("", "not clear"), ("bright", "bright, good daylight"), ("normal", "normal"),
                ("dark", "dark: windows onto a wall, a narrow yard or a building close by"),
                ("own_garden", "own yard, garden or terrace"), ("italian_yard", "in an old Italian yard"),
                ("low_quality", "low quality: small windows, bars, low ceiling, worn entrance")]
# Confidence problem -> the form field that answers it
PROBLEM_FIELD = {"few_comparables": "house_number", "comparables_disagree": "complex_name",
                 "no_same_street": "house_number", "street_unknown": "street",
                 "street_thin": "house_number", "renovation_unclear": "condition",
                 "frame": "condition", "commercial_status": "legal_status", "building_unidentified": "house_number"}


def neighbourhoods():
    return sorted(((name.title(), uid) for name, uid in myhome.URBAN_IDS.items()))


def latin(name):
    return name.lower().translate(streets._LAT)


def street_names(urban_id):
    """The street names seen in a neighbourhood's listings, as written and in Latin letters, most listed first.
    A Latin name resolves by its surname (resolve_street), so "abashidze i" finds "აბაშიძე ი"."""
    rows = {}
    for key, sid in streets.table()["names"].items():
        u, name = key.split("|", 1)
        if u == str(urban_id):
            for label in (name, latin(name)):
                rows[label] = max(rows.get(label, 0), streets._listings(urban_id, sid))
    return sorted(rows, key=lambda k: -rows[k])


def resolve_street(urban_id, text, listed_street_id=None):
    """Where the street is in the street table: {"status", "urban_id", "street_id", "listings", ...}.
    status: listing (from the link), found, moved (myhome files it under a neighbouring neighbourhood),
    unknown (with "suggestions") or missing."""
    def hit(status, u, sid, **more):
        return {"status": status, "urban_id": u, "street_id": sid, "listings": streets._listings(u, sid), **more}
    if listed_street_id:
        return hit("listing", urban_id, listed_street_id)
    if not text:
        return {"status": "missing", "urban_id": urban_id}
    sid = streets.street_id_for(urban_id, text)
    if sid:
        return hit("found", urban_id, sid)
    found = {p for k in streets.street_keys(text) for p in streets._by_key().get(k, ())}
    here = [p for p in found if p[0] == urban_id]
    if here:
        return hit("found", *max(here, key=lambda p: streets._listings(*p)))
    districts = streets.table().get("districts", {})
    mine = districts.get(str(urban_id))
    near = [p for p in found if mine and districts.get(str(p[0])) == mine and streets._listings(*p) >= streets.STATED_MIN]
    if near:
        u, sid = max(near, key=lambda p: streets._listings(*p))
        names = {v: k.title() for k, v in myhome.URBAN_IDS.items()}
        return hit("moved", u, sid, listed_urban_id=urban_id, urban_name=names.get(u, str(u)))
    typed = latin(streets.normalise(text) or text)  # compared in Latin letters: typos in either alphabet
    known = list(dict.fromkeys(latin(n) for n in street_names(urban_id)))
    return {"status": "unknown", "urban_id": urban_id,
            "suggestions": difflib.get_close_matches(typed, known, n=5, cutoff=0.6)}


def _number(form, key, kind, label, required=False, low=None, high=None):
    raw = str(form.get(key) or "").strip().replace(",", ".")
    if not raw:
        if required:
            raise ValueError(f"{label} is needed.")
        return None
    try:
        x = float(raw)
    except ValueError:
        raise ValueError(f"{label}: {raw!r} is not a number.") from None
    if kind is int:
        if x != int(x):
            raise ValueError(f"{label} must be a whole number.")
        x = int(x)
    if (low is not None and x < low) or (high is not None and x > high):
        raise ValueError(f"{label} must be between {low} and {high}.")
    return x


def read_form(form):
    """The form's fields as estimate_price arguments (ValueError with a plain message if something is off)."""
    f = {
        "urban_id": _number(form, "neighbourhood", int, "The neighbourhood", required=True),
        "area": _number(form, "area", float, "The area", required=True, low=10, high=2000),
        "floor": _number(form, "floor", int, "The floor", required=True, low=-2, high=100),
        "total_floors": _number(form, "total_floors", int, "The number of floors", required=True, low=1, high=100),
        "rooms": _number(form, "rooms", int, "Rooms", low=1, high=20),
        "bedrooms": _number(form, "bedrooms", int, "Bedrooms", low=0, high=20),
        "build_year": _number(form, "build_year", int, "The year built", low=1800, high=date.today().year + 6),
        "listing_id": _number(form, "listing_id", int, "The listing ID"),
        "street_id": _number(form, "street_id", int, "The street ID"),
        "bank_figure": _number(form, "bank_figure", float, "The bank's figure", low=1000),
        "asking_usd": _number(form, "asking_usd", float, "The asking price"),
    }
    if f["floor"] > f["total_floors"]:
        raise ValueError("The floor is above the building's number of floors.")
    if f["urban_id"] not in myhome.URBAN_IDS.values():
        raise ValueError("Pick the neighbourhood from the list.")
    if form.get("building") not in ("old", "new"):
        raise ValueError("Say whether it is an old or a new building.")
    if form.get("condition") not in dict(CONDITIONS):
        raise ValueError("Pick the flat's condition.")
    if form.get("legal_status") not in (None, "", "residential", "commercial"):
        raise ValueError("Registered as residential or commercial, or leave it as don't know.")
    if form.get("first_floor") not in (None, *dict(FIRST_FLOORS)):
        raise ValueError("Pick the kind of first floor from the list.")
    category = int(form["condition"]) if form["condition"].isdigit() else None
    text = {k: (str(form.get(k) or "").strip() or None) for k in ("street", "house_number", "complex_name")}
    return f | text | {
        "building": form["building"], "condition": form["condition"] if category is None else CATEGORY_LEVEL[category],
        "renovation_looks": None if category is None else [category],
        "no_elevator": form.get("lift") == "no",
        "attic": bool(form.get("attic")), "half_basement": bool(form.get("half_basement")),
        "first_floor": (form.get("first_floor") or None) if f["floor"] == 1 else None,
        "legal_status": form.get("legal_status") or None,
        "balcony": {"yes": True, "no": False}.get(form.get("balcony")),
    }


def questions(f, where, result):
    """What to ask next: [{"field", "text", "effect"}], the ones that change the price first. Every confidence
    problem is listed; a plain question is left out when its field is already asked about."""
    out = []

    def ask(field, text, effect, always=False):
        if field and (always or all(q["field"] != field for q in out)):
            out.append({"field": field, "text": text, "effect": effect})
    if where["status"] == "missing":
        ask("street", "Which street is it on? Streets of one neighbourhood differ by 20% or more.", "changes the price")
    elif where["status"] == "unknown":
        ask("street", f"I don't know the street “{f['street']}” in this neighbourhood. Check the spelling"
            + (" or pick one of these:" if where.get("suggestions") else " (Georgian or English both work)."),
            "changes the price")
    if f["floor"] == 1 and not f["first_floor"] and not f["half_basement"]:
        ask("first_floor", "What kind of first floor is it: bright, dark, own garden, Italian yard?", "changes the price")
    if f["building"] == "new" and not f["complex_name"]:
        ask("complex_name", "Is it in a named residential complex? Which one?", "changes the price if it is known")
    if f["rooms"] is None:
        ask("rooms", "How many rooms (with the living room), and how many bedrooms?", "used to compare")
    for p in (result or {}).get("confidence_problems") or []:
        if p["code"] == "street_unknown" and where["status"] in ("missing", "unknown"):
            continue  # the street question above says it
        field = "house_number" if p["code"] == "comparables_disagree" and f["building"] == "old" else PROBLEM_FIELD.get(p["code"])
        ask(field, f"{p['why'][0].upper()}{p['why'][1:]}. Would help: {p['would_help']}.", "raises the confidence",
            always=True)
    for field, text in (("house_number", "What is the house number?"),
                        ("build_year", "What year was the building finished?"),
                        ("legal_status", "Is the flat registered as residential or commercial?"),
                        ("balcony", "Does it have a balcony?")):
        if f.get(field) is None:
            ask(field, text, "saved, not in the price yet")
    return out


def quote(form):
    """The quote for the form's facts, as the page shows it."""
    f = read_form(form)
    where = resolve_street(f["urban_id"], f["street"], f["street_id"])
    summary, r = estimate_price.func(
        neighbourhood=str(where.get("urban_id") or f["urban_id"]), area=f["area"], floor=f["floor"],
        total_floors=f["total_floors"], building=f["building"], condition=f["condition"],
        renovation_looks=f["renovation_looks"],
        no_elevator=f["no_elevator"], rooms=f["rooms"], bedrooms=f["bedrooms"], street=f["street"],
        street_id=where.get("street_id"), complex_name=f["complex_name"], attic=f["attic"],
        half_basement=f["half_basement"], first_floor=f["first_floor"], build_year=f["build_year"],
        legal_status=f["legal_status"], balcony=f["balcony"], house_number=f["house_number"],
        exclude_listing_ids=[f["listing_id"]] if f["listing_id"] else None)
    out = {"ok": bool(r.get("ok")), "street": where, "questions": questions(f, where, r)}
    if not r.get("ok"):
        out["message"] = summary
        return out
    level = r["asking_level_usd_m2"]
    closest = sorted((c for c in r["comparables"] if not c["outlier"]), key=lambda c: abs(c["adjusted_usd_m2"] - level))
    out |= {k: r[k] for k in ("bank_appraisal", "bank_appraisal_range", "likely_sale", "liquidation", "confidence",
                              "confidence_problems", "comparables_used", "listings_read", "same_street_comparables",
                              "asking_level_usd_m2", "neighbourhood_level_usd_m2", "street_level", "complex")}
    out["closest"] = closest[:10]
    out["summary"] = summary
    if f["bank_figure"]:
        out["check"] = {"bank": f["bank_figure"], "miss_pct": round((r["bank_appraisal"] / f["bank_figure"] - 1) * 100, 1)}
    if f["asking_usd"]:
        out["asking"] = {"usd": f["asking_usd"], "vs_likely_top_pct": round((f["asking_usd"] / r["likely_sale"][1] - 1) * 100, 1)}
    save_quote(f, out)
    return out


def save_quote(f, out):
    row = {"time": datetime.now().isoformat(timespec="seconds"), "facts": {k: v for k, v in f.items() if v is not None},
           "street_status": out["street"]["status"], "bank_appraisal": out["bank_appraisal"],
           "confidence": out["confidence"], "problems": [p["code"] for p in out["confidence_problems"]],
           "comparables_used": out["comparables_used"], **({"miss_pct": out["check"]["miss_pct"]} if "check" in out else {})}
    with open(QUOTES, "a") as fh:
        fh.write(json.dumps(row, ensure_ascii=False) + "\n")


def from_listing(link):
    """The form's fields from a myhome.ge listing (no photo check: its condition is the site's label)."""
    s = client().listing(link)
    usd = (s.get("price") or {}).get("2") or {}
    status = s.get("status_id")
    return {
        "listing_id": s.get("id"), "neighbourhood": s.get("urban_id"), "urban_name": s.get("urban_name"),
        "street": s.get("address"), "street_id": s.get("street_id"), "area": s.get("area"),
        "floor": s.get("floor"), "total_floors": s.get("total_floors"),
        "building": "old" if status == 1 else "new" if status in (2, 3) else "",
        "condition": SITE_CONDITION.get(s.get("condition_id"), ""),
        "site_condition": CONDITION_NAMES.get(s.get("condition_id"), "not given"),
        "rooms": s.get("room_type_id"), "bedrooms": s.get("bedroom_type_id"),
        "asking_usd": usd.get("price_total"),
        "description": (s.get("comment") or "").replace("<br />", " ")[:1200],
    }


class Handler(BaseHTTPRequestHandler):
    def _send(self, body, status=200, kind="application/json; charset=utf-8"):
        data = body.encode() if isinstance(body, str) else body
        self.send_response(status)
        self.send_header("Content-Type", kind)
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def _json(self, obj, status=200):
        self._send(json.dumps(obj, ensure_ascii=False), status)

    def do_GET(self):
        url = urlparse(self.path)
        q = {k: v[0] for k, v in parse_qs(url.query).items()}
        if url.path == "/":
            self._send(page(), kind="text/html; charset=utf-8")
        elif url.path == "/api/streets":
            try:
                self._json(street_names(int(q.get("urban", ""))))
            except ValueError:
                self._json([])
        elif url.path == "/api/listing":
            try:
                self._json(from_listing(q.get("link", "")))
            except myhome.BlockedError:
                self._json({"error": "myhome.ge showed a bot check. Fill the form by hand, or try later."}, 502)
            except Exception as e:
                self._json({"error": f"Could not read the listing: {e}"}, 502)
        else:
            self._send("not found", 404, "text/plain")

    def do_POST(self):
        if urlparse(self.path).path != "/api/quote":
            return self._send("not found", 404, "text/plain")
        try:
            form = json.loads(self.rfile.read(int(self.headers.get("Content-Length") or 0)) or b"{}")
            self._json(quote(form))
        except ValueError as e:
            self._json({"ok": False, "message": str(e)}, 400)
        except Exception as e:
            self._json({"ok": False, "message": f"Something went wrong: {type(e).__name__}: {e}"}, 500)


def _options(pairs, selected=None):
    from html import escape
    return "".join(f'<option value="{escape(str(v))}"{" selected" if v == selected else ""}>{escape(label)}</option>'
                   for v, label in pairs)


def page():
    from html import escape
    names = sorted({c["name"] for c in complexes.table()["complexes"].values()})
    return (PAGE.replace("{{NEIGHBOURHOODS}}", _options([("", "choose...")] + [(u, n) for n, u in neighbourhoods()]))
                .replace("{{CONDITIONS}}", _options([("", "choose...")] + CONDITIONS))
                .replace("{{FIRST_FLOORS}}", _options(FIRST_FLOORS))
                .replace("{{COMPLEXES}}", "".join(f'<option value="{escape(n)}">' for n in names)))


PAGE = """<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Apartment valuation</title>
<style>
:root{--ink:#1d232a;--muted:#5f6b76;--line:#d9dee3;--bg:#f6f7f8;--card:#fff;--accent:#1f5fae;--good:#1d7a46;--warn:#a86400;--bad:#b3261e}
*{box-sizing:border-box}body{margin:0;font:15px/1.45 -apple-system,BlinkMacSystemFont,"Segoe UI",sans-serif;color:var(--ink);background:var(--bg)}
header{padding:18px 28px;border-bottom:1px solid var(--line);background:var(--card)}h1{margin:0;font-size:20px}header p{margin:4px 0 0;color:var(--muted)}
main{display:grid;grid-template-columns:minmax(360px,520px) 1fr;gap:24px;padding:24px 28px;align-items:start}
@media(max-width:900px){main{grid-template-columns:1fr}}
section.card{background:var(--card);border:1px solid var(--line);border-radius:10px;padding:16px 18px;margin-bottom:16px}
h2{font-size:13px;text-transform:uppercase;letter-spacing:.04em;color:var(--muted);margin:0 0 10px}
label{display:block;font-weight:600;margin:10px 0 4px}label .hint{font-weight:400;color:var(--muted)}
input,select{width:100%;padding:8px 10px;border:1px solid var(--line);border-radius:7px;font:inherit;background:#fff}
input:focus,select:focus{outline:2px solid var(--accent);border-color:var(--accent)}
.row{display:grid;grid-template-columns:1fr 1fr;gap:12px}.row3{display:grid;grid-template-columns:1fr 1fr 1fr;gap:12px}
.choice{display:flex;gap:16px;flex-wrap:wrap}.choice label{font-weight:400;display:flex;gap:6px;align-items:center;margin:4px 0}
.choice input{width:auto}.note{color:var(--muted);font-size:13px;margin-top:4px}
.flag{background:#fff7e0;border:1px solid #f0d58a;border-radius:7px;padding:8px 10px;font-size:13px;margin-top:8px}
button{font:inherit;border-radius:7px;border:1px solid var(--accent);background:var(--accent);color:#fff;padding:10px 16px;cursor:pointer;font-weight:600}
button.ghost{background:#fff;color:var(--accent)}button:disabled{opacity:.5;cursor:wait}
.linkrow{display:flex;gap:8px}.linkrow input{flex:1}
.ask{outline:3px solid #f0b400;outline-offset:2px;border-radius:7px}
.big{font-size:34px;font-weight:700;margin:2px 0}.muted{color:var(--muted)}
.badge{display:inline-block;padding:2px 10px;border-radius:999px;font-weight:700;font-size:13px;color:#fff}
.high{background:var(--good)}.medium{background:var(--warn)}.low{background:var(--bad)}
.prices{display:grid;grid-template-columns:repeat(3,1fr);gap:12px;margin:12px 0}.prices div{border:1px solid var(--line);border-radius:8px;padding:10px}
.prices b{display:block;font-size:18px}
ul.q{padding-left:0;list-style:none;margin:0}ul.q li{border:1px solid var(--line);border-radius:8px;padding:10px;margin-bottom:8px;display:flex;justify-content:space-between;gap:12px;align-items:center}
ul.q li small{display:block;color:var(--muted)}ul.q button{padding:6px 10px;white-space:nowrap}
.sugg button{margin:6px 6px 0 0;padding:4px 10px}
table{width:100%;border-collapse:collapse;font-size:13px}th,td{text-align:left;padding:6px 8px;border-bottom:1px solid var(--line)}th{color:var(--muted);font-weight:600}
.miss{font-weight:700}.miss.ok{color:var(--good)}.miss.near{color:var(--warn)}.miss.far{color:var(--bad)}
.error{color:var(--bad);font-weight:600}details{margin-top:10px}pre{white-space:pre-wrap;font-size:12px;background:var(--bg);padding:10px;border-radius:8px}
</style></head><body>
<header><h1>Apartment valuation</h1><p>Fill in what you know about the flat. The quote comes from live myhome.ge listings and says what would make it firmer.</p></header>
<main>
<form id="form" autocomplete="off">
<section class="card"><h2>Start from a listing (optional)</h2>
<div class="linkrow"><input id="link" placeholder="myhome.ge link or listing ID"><button type="button" class="ghost" id="fill">Fill from listing</button></div>
<div class="note" id="fillnote">Fills the form from the listing; check every field, the site is often wrong.</div>
<input type="hidden" name="listing_id" id="listing_id"><input type="hidden" name="street_id" id="street_id"><input type="hidden" name="asking_usd" id="asking_usd">
</section>
<section class="card"><h2>Where</h2>
<label for="neighbourhood">Neighbourhood</label><select name="neighbourhood" id="neighbourhood" required>{{NEIGHBOURHOODS}}</select>
<div class="row"><div><label for="street">Street <span class="hint">(Georgian or English)</span></label><input name="street" id="street" list="streets"><datalist id="streets"></datalist></div>
<div><label for="house_number">House number</label><input name="house_number" id="house_number"></div></div>
<div id="streetnote" class="note"></div>
<label for="complex_name">Residential complex <span class="hint">(if it has a name)</span></label><input name="complex_name" id="complex_name" list="complexes"><datalist id="complexes">{{COMPLEXES}}</datalist>
</section>
<section class="card"><h2>The flat</h2>
<div class="row3"><div><label for="area">Area, m²</label><input name="area" id="area" inputmode="decimal" required></div>
<div><label for="floor">Floor</label><input name="floor" id="floor" inputmode="numeric" required></div>
<div><label for="total_floors">Floors in building</label><input name="total_floors" id="total_floors" inputmode="numeric" required></div></div>
<div class="row"><div><label for="rooms">Rooms <span class="hint">(with living room)</span></label><input name="rooms" id="rooms" inputmode="numeric"></div>
<div><label for="bedrooms">Bedrooms</label><input name="bedrooms" id="bedrooms" inputmode="numeric"></div></div>
<label>Building</label><div class="choice" id="building"><label><input type="radio" name="building" value="old"> Old (Soviet era or older)</label><label><input type="radio" name="building" value="new"> New</label></div>
<label for="condition">Condition</label><select name="condition" id="condition" required>{{CONDITIONS}}</select>
<div id="condnote"></div>
<label>Lift</label><div class="choice" id="lift"><label><input type="radio" name="lift" value="yes" checked> Yes</label><label><input type="radio" name="lift" value="no"> No</label></div>
<div class="choice"><label><input type="checkbox" name="attic" id="attic"> The flat is an attic (mansard) floor</label><label><input type="checkbox" name="half_basement" id="half_basement"> Partly below street level</label></div>
<div id="ffbox" hidden><label for="first_floor">First floor: what kind</label><select name="first_floor" id="first_floor">{{FIRST_FLOORS}}</select></div>
</section>
<section class="card"><h2>Owner's facts</h2>
<div class="row"><div><label for="build_year">Year the building was finished</label><input name="build_year" id="build_year" inputmode="numeric"></div>
<div><label for="legal_status">Registered as</label><select name="legal_status" id="legal_status"><option value="">don't know</option><option value="residential">residential</option><option value="commercial">commercial (non-residential)</option></select></div></div>
<label>Balcony</label><div class="choice" id="balcony"><label><input type="radio" name="balcony" value="" checked> Don't know</label><label><input type="radio" name="balcony" value="yes"> Yes</label><label><input type="radio" name="balcony" value="no"> No</label></div>
<div class="note">Saved with the quote. No balcony lowers the price of a new-building flat above the first floor (x0.95); commercial status lowers the confidence.</div>
</section>
<section class="card"><h2>Testing only</h2>
<label for="bank_figure">The bank's valuation, USD <span class="hint">(never used in the price: shows our miss)</span></label><input name="bank_figure" id="bank_figure" inputmode="numeric">
</section>
<button type="submit" id="go">Value it</button> <span class="muted" id="wait"></span>
</form>
<div id="result"><section class="card muted">The quote appears here.</section></div>
</main>
<script>
const $=id=>document.getElementById(id);
function el(tag,attrs,...kids){const e=document.createElement(tag);for(const[k,v]of Object.entries(attrs||{})){if(k==='class')e.className=v;else if(k.startsWith('on'))e.addEventListener(k.slice(2),v);else e.setAttribute(k,v)}for(const k of kids.flat()){if(k==null||k===false)continue;e.append(k.nodeType?k:String(k))}return e}
const usd=x=>'$'+Math.round(x).toLocaleString('en-US');
async function loadStreets(){const u=$('neighbourhood').value;if(!u)return;const r=await fetch('/api/streets?urban='+u);const names=await r.json();$('streets').replaceChildren(...names.map(n=>el('option',{value:n})))}
$('neighbourhood').addEventListener('change',()=>{loadStreets();$('street_id').value=''});
$('street').addEventListener('input',()=>{$('street_id').value=''});
function firstFloor(){$('ffbox').hidden=$('floor').value.trim()!=='1'}
$('floor').addEventListener('input',firstFloor);
function setRadio(name,v){document.querySelectorAll(`input[name=${name}]`).forEach(i=>i.checked=i.value===String(v))}
$('fill').addEventListener('click',async()=>{const link=$('link').value.trim();if(!link)return;$('fill').disabled=true;$('fillnote').textContent='Reading the listing...';
 try{const r=await fetch('/api/listing?link='+encodeURIComponent(link));const d=await r.json();if(d.error){$('fillnote').textContent=d.error;return}
  const sel=$('neighbourhood');if(![...sel.options].some(o=>o.value==String(d.neighbourhood)))sel.append(el('option',{value:d.neighbourhood},d.urban_name||d.neighbourhood));
  sel.value=d.neighbourhood;await loadStreets();
  for(const k of['street','area','floor','total_floors','rooms','bedrooms','listing_id','street_id','asking_usd','condition'])if(d[k]!=null&&$(k))$(k).value=d[k];
  setRadio('building',d.building);firstFloor();
  $('condnote').replaceChildren(el('div',{class:'flag'},`The site labels it "${d.site_condition}". Check the photos and pick the level they show: the label is often wrong.`));
  $('fillnote').replaceChildren(`Filled from listing ${d.listing_id}`, d.asking_usd?`, which asks ${usd(d.asking_usd)} (not used in the price).`:'.', ' Check every field, and add what the listing leaves out.',
   d.description?el('details',{},el('summary',{},'The seller\\'s description'),el('pre',{},d.description)):'');
 }catch(e){$('fillnote').textContent='Could not read the listing: '+e}finally{$('fill').disabled=false}});
function focusField(f){const t=$(f)||document.querySelector(`[name=${f}]`);if(!t)return;const box=t.closest('.choice')||t;document.querySelectorAll('.ask').forEach(x=>x.classList.remove('ask'));box.classList.add('ask');box.scrollIntoView({behavior:'smooth',block:'center'});if(t.focus)t.focus()}
function render(d){const out=$('result');out.replaceChildren();
 if(!d.ok){out.append(el('section',{class:'card'},el('p',{class:'error'},d.message||'No quote.')));if(d.questions&&d.questions.length)out.append(askCard(d));return}
 const lo=d.bank_appraisal_range[0],hi=d.bank_appraisal_range[1];
 const head=el('section',{class:'card'},el('h2',{},'Bank-appraisal level'),el('div',{class:'big'},usd(d.bank_appraisal)),
  el('div',{class:'muted'},`±1.5%: ${usd(lo)} – ${usd(hi)}`),
  el('p',{},'Confidence ',el('span',{class:'badge '+d.confidence},d.confidence),` · ${d.comparables_used} comparables from ${d.listings_read} live listings`),
  d.check?el('p',{},'Bank said ',usd(d.check.bank),': we are ',el('span',{class:'miss '+(Math.abs(d.check.miss_pct)<=3?'ok':Math.abs(d.check.miss_pct)<=5?'near':'far')},(d.check.miss_pct>0?'+':'')+d.check.miss_pct+'%')):'',
  el('div',{class:'prices'},el('div',{},'Likely sale',el('b',{},`${usd(d.likely_sale[0])} – ${usd(d.likely_sale[1])}`)),
   el('div',{},'Sell within a week',el('b',{},`${usd(d.liquidation[0])} – ${usd(d.liquidation[1])}`)),
   el('div',{},'Asking level',el('b',{},`${usd(d.asking_level_usd_m2)}/m²`))),
  d.asking?el('p',{class:'muted'},`The listing asks ${usd(d.asking.usd)}: ${d.asking.vs_likely_top_pct>0?'+':''}${d.asking.vs_likely_top_pct}% against the top of the likely sale range.`):'',
  el('p',{class:'muted'},howPriced(d)),
  el('p',{class:'muted'},'An estimate from current listings, not an official appraisal.'));
 out.append(head);if(d.questions.length)out.append(askCard(d));
 out.append(el('section',{class:'card'},el('h2',{},'Closest comparables'),el('table',{},el('tr',{},...['m²','floor','condition','asks','$/m²','adjusted $/m²',''].map(h=>el('th',{},h))),
  ...d.closest.map(c=>el('tr',{},el('td',{},c.area),el('td',{},c.floor),el('td',{},c.condition),el('td',{},usd(c.ask_usd)),el('td',{},c.ask_usd_m2),el('td',{},c.adjusted_usd_m2),el('td',{},el('a',{href:c.url,target:'_blank',rel:'noopener'},'open'))))),
  el('details',{},el('summary',{},'Full summary'),el('pre',{},d.summary))));
 out.scrollIntoView({behavior:'smooth'})}
function howPriced(d){const s=d.street||{};let t=`Neighbourhood level ${usd(d.neighbourhood_level_usd_m2)}/m²`;
 if(d.complex&&d.complex.applied)t+=`, complex ${d.complex.name} ×${d.complex.factor}`;else if(d.street_level)t+=`, street ×${d.street_level.factor} from ${d.street_level.listings} listings on it`;else t+=', street level unknown';
 t+=`, ${d.same_street_comparables} comparables on the same street.`;if(s.status==='moved')t+=` myhome files this street under ${s.urban_name}: priced there.`;return t}
function askCard(d){return el('section',{class:'card'},el('h2',{},'To firm up the quote, tell me'),el('ul',{class:'q'},...d.questions.map(q=>el('li',{},
  el('div',{},q.text,el('small',{},q.effect),q.field==='street'&&d.street&&d.street.suggestions&&d.street.suggestions.length?el('div',{class:'sugg'},...d.street.suggestions.map(s=>el('button',{type:'button',class:'ghost',onclick:()=>{$('street').value=s;$('street_id').value='';focusField('street')}},s))):''),
  el('button',{type:'button',class:'ghost',onclick:()=>focusField(q.field)},'Answer')))),el('p',{class:'note'},'Fill in what you can and press Value it again.'))}
$('form').addEventListener('submit',async ev=>{ev.preventDefault();const data=Object.fromEntries(new FormData($('form')).entries());
 $('go').disabled=true;const t0=Date.now();const tick=setInterval(()=>$('wait').textContent=`Reading live listings... ${Math.round((Date.now()-t0)/1000)} s (usually under a minute)`,500);
 try{const r=await fetch('/api/quote',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(data)});render(await r.json())}
 catch(e){render({ok:false,message:'The server did not answer: '+e})}finally{clearInterval(tick);$('wait').textContent='';$('go').disabled=false}});
</script></body></html>"""


def main():
    server = ThreadingHTTPServer(("127.0.0.1", PORT), Handler)
    print(f"Apartment valuation form: http://localhost:{PORT}")
    server.serve_forever()


if __name__ == "__main__":
    main()

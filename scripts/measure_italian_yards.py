# Italian-yard traits (the user's points, 10 Dec 2026): street vs yard view, bathroom/kitchen outside the flat,
# structural damage, own entrance. Asking $/m2 against the neighbourhood x building type x condition x size cell.
import gzip, json, random, re, statistics as st, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from apartment_estimator.estimate import floor_factor, size_band
SRC = sys.argv[1] if len(sys.argv) > 1 else Path(__file__).resolve().parents[1] / "data" / "market_full.json.gz"
c = json.loads(gzip.decompress(open(SRC, "rb").read()))["listings"]
seen, rows = set(), []
for x in c:
    key = (x["urban_id"], x["street_id"], round(x["area"] or 0), x["floor"], x["total_floors"], round(x["usd"] or 0, -3))
    if key in seen or not x.get("usd_m2") or x.get("price_from") or (x.get("floor") or 0) <= 0: continue
    seen.add(key); rows.append({**x, "pm": x["usd_m2"] / floor_factor(x["floor"], x["total_floors"])})
cells = {}
for x in rows: cells.setdefault((x["urban_id"], x["status_id"], x["condition_id"], size_band(x["area"])), []).append(x["pm"])
med = {k: st.median(v) for k, v in cells.items() if len(v) >= 5}
for x in rows:
    m = med.get((x["urban_id"], x["status_id"], x["condition_id"], size_band(x["area"])))
    x["rel"] = x["pm"] / m if m else None
R = lambda *p: re.compile("|".join(p), re.I)
TRAITS = {
  "italian": R(r"italian[- ]?(style[- ]?|type[- ]?)?(inner[- ]?)?(court)?yard", r"italian[- ]style(?!\s+(furniture|design|kitchen|tiles))", r"იტალიურ(ი)? ეზო", r"იტალიური ტიპის"),
  "street-facing": R(r"(fac\w*|overlook\w*|open\w*|look\w*|view\w*|windows?)\s+(on|to|onto|at|of|towards?)?\s*the\s+(main\s+)?street\b", r"street[- ]side", r"street view", r"ქუჩის მხარე", r"ქუჩაზე გადი", r"ქუჩის ხედ"),
  "yard-facing": R(r"(fac\w*|overlook\w*|open\w*|look\w*|view\w*|windows?)\s+(on|to|onto|at|of|towards?)?\s*the\s+(inner\s+|italian\s+)?(court)?yard", r"yard[- ]side", r"yard view", r"ეზოს მხარე", r"ეზოზე გადი", r"ეზოს ხედ"),
  "bath/kitchen outside": R(r"(shared|common)\s+(bathroom|toilet|kitchen|wc|wet)", r"(bathroom|toilet|wc|kitchen)\s+(is\s+)?(located\s+)?(on|in)\s+the\s+(balcony|hallway|corridor|yard|staircase|entrance|gallery|veranda)", r"(bathroom|toilet|wc)\s+(is\s+)?outside", r"outside\s+(bathroom|toilet|wc)", r"საერთო სველი", r"სველი წერტილი (აივანზე|გარეთ|ეზოში|დერეფანში)"),
  "structural / emergency": R(r"emergency", r"dilapidat", r"ავარიულ", r"\bcracks?\b", r"ბზარ", r"structural", r"(needs?|requires?)\s+(a\s+)?(major|capital|complete|full|total)\s+(repair|renovation|overhaul)", r"capital repair"),
  "own entrance": R(r"(separate|private|own|independent|individual)\s+entrance", r"entrance (directly )?from the street", r"ცალკე შესასვლელ", r"დამოუკიდებელი შესასვლელ", r"ინდივიდუალური შესასვლელ"),
}
for x in rows:
    t = x.get("text") or ""
    x["tr"] = {k for k, rx in TRAITS.items() if rx.search(t)}
def show(label, g):
    v = [x["rel"] for x in g if x["rel"]]
    if len(v) < 3: print(f"  {label:<42} {len(v):5} listings: too few"); return
    m = st.median(v); boots = sorted(st.median(random.choices(v, k=len(v))) for _ in range(400))
    print(f"  {label:<42} {len(v):5} listings: {100*(m-1):+5.1f}%  (95% range {100*(boots[10]-1):+.1f} to {100*(boots[389]-1):+.1f})")
random.seed(1)
old = [x for x in rows if x["status_id"] == 1]
ita = [x for x in old if "italian" in x["tr"]]
print(f"{len(rows):,} listings after reposts; old buildings {len(old):,}; mentioning Italian {len(ita)}")
print("Old buildings, against same neighbourhood/condition/size:")
show("mentions Italian (yard / building)", ita)
show("not Italian", [x for x in old if "italian" not in x["tr"]])
for t in ["street-facing", "yard-facing", "bath/kitchen outside", "structural / emergency", "own entrance"]:
    print(f"{t}:")
    show("  in Italian listings", [x for x in ita if t in x["tr"]])
    show("  in all other old buildings", [x for x in old if t in x["tr"] and "italian" not in x["tr"]])
print("Italian, no trait mentioned:")
show("", [x for x in ita if not (x["tr"] - {"italian"})])
print("\nexamples, bath/kitchen outside:")
for x in [x for x in old if "bath/kitchen outside" in x["tr"]][:6]:
    m = TRAITS["bath/kitchen outside"].search(x["text"]); print("   ", x["id"], f"{100*((x['rel'] or 1)-1):+.0f}%", "…" + x["text"][max(0, m.start()-60):m.end()+40] + "…")
print("examples, structural:")
for x in [x for x in old if "structural / emergency" in x["tr"]][:6]:
    m = TRAITS["structural / emergency"].search(x["text"]); print("   ", x["id"], f"{100*((x['rel'] or 1)-1):+.0f}%", "…" + x["text"][max(0, m.start()-60):m.end()+40] + "…")

"""A page to fill in, by eye, what the program gets wrong most: the building and the renovation of a test flat.

    .venv/bin/python scripts/hand_facts.py   ->   http://localhost:8770      (or the "fill-in" preview)

Asked for by the user on 13 Dec 2026: they look at the photos and type the facts, so the program can learn from them.
Only the 112 worked-on flats, never the set-aside ones. Answers: data/hand_facts_112.json. Shows the photos and the
blind text, never the bank value, our price, our own readings or which flats we miss, so none of it steers the answers (the ad
itself may name the bank value). Saves every change at once. The first START flats hold our misses over 10% mixed
evenly with flats we price well, so the user can stop anywhere and still have both kinds.
"""
from datetime import datetime
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
import os
from pathlib import Path
import random
import re
import threading

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "data" / "hand_facts_112.json"
PHOTOS = ROOT / "data" / "photos"
PORT = 8770
RUNS = ["0215", "0242", "0250", "0251", "0345"]  # 13 Dec 2026, the later one counts
START = 36
LOCK = threading.Lock()
TYPES = {".webp": "image/webp", ".jpg": "image/jpeg"}
FIELDS = {"age", "quality", "complex_name", "street", "house_number", "neighbourhood", "floor", "total_floors",
          "lift", "condition", "balcony", "first_floor", "special", "spot", "light", "view", "layout", "notes", "done"}


def flats():
    apartments = {a["blind_key"]: a for a in json.loads((ROOT / "data" / "bank_valuations.json").read_text())["apartments"]
                  if a.get("blind_key") and not a.get("holdout")}
    inputs, missed = {}, {}
    for run in RUNS:
        for line in open(ROOT / "data" / "blind_results" / f"2026-12-13_{run}.jsonl"):
            r = json.loads(line)
            if r["key"] in apartments and r.get("error_pct") is not None:
                inputs[r["key"]], missed[r["key"]] = r.get("inputs") or {}, abs(r["error_pct"]) > 10 + 1e-6
    rnd = random.Random(13)
    large = sorted(k for k, m in missed.items() if m)
    others = sorted(set(missed) - set(large))
    rnd.shuffle(others)
    # spread evenly: any first part of the list holds both kinds
    rnd.shuffle(large)
    good = others[:START - len(large)]
    first = [k for _, k in sorted([((n + rnd.random()) / len(large), k) for n, k in enumerate(large)]
                                  + [((n + rnd.random()) / len(good), k) for n, k in enumerate(good)])]
    out = []
    for key in first + others[START - len(large):]:
        a, i = apartments[key], inputs.get(key) or {}
        flat, text = a["apartment"], a["description_blind"]
        out.append({
            "key": key, "url": a["url"], "area": i.get("area") or flat.get("area_m2"), "rooms": i.get("rooms") or flat.get("rooms"),
            "floor": i.get("floor") or flat.get("floor"), "total_floors": i.get("total_floors") or flat.get("floors_total"),
            "neighbourhood": a["location"].get("neighbourhood") or "", "street": a["location"].get("address") or "",
            "complex_name": i.get("complex_name") or "", "text": text.get("en") or text.get("ka") or "",
            "photos": sorted(p.name for p in (PHOTOS / key).iterdir() if p.suffix in TYPES)})
    return out


def answers():
    return json.loads(OUT.read_text()) if OUT.exists() else {}


def save(key, facts):
    with LOCK:
        everything = answers()
        everything[key] = {**facts, "saved": datetime.now().isoformat(timespec="seconds")}
        part = OUT.with_suffix(".tmp")
        part.write_text(json.dumps(everything, ensure_ascii=False, indent=1))
        os.replace(part, OUT)


PAGE = """<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Flats to fill in</title><style>
:root{--ink:#1d232a;--muted:#5f6b76;--line:#d9dee3;--bg:#f6f7f8;--card:#fff;--accent:#1f5fae;--on:#e8f0fa;--good:#1d7a46}
*{box-sizing:border-box}body{margin:0;font:15px/1.45 -apple-system,BlinkMacSystemFont,"Segoe UI",sans-serif;color:var(--ink);background:var(--bg)}
header{position:sticky;top:0;z-index:2;background:var(--card);border-bottom:1px solid var(--line);padding:10px 20px;display:flex;gap:16px;align-items:center;flex-wrap:wrap}
h1{font-size:17px;margin:0}header .muted{flex:1}.muted{color:var(--muted)}.small{font-size:13px}
nav{display:flex;flex-wrap:wrap;gap:5px;padding:10px 20px;background:var(--card);border-bottom:1px solid var(--line);align-items:center}
nav button{width:32px;height:28px;padding:0;font-size:13px;background:var(--card);color:var(--ink);border:1px solid var(--line)}
nav button.some{border-color:var(--accent)}nav button.done{background:var(--good);border-color:var(--good);color:#fff}nav button.here{outline:3px solid var(--accent);outline-offset:1px}
nav i{width:100%;font-style:normal}nav button.more{width:auto;border:0;padding:0;color:var(--accent);font-weight:400;background:none;flex-basis:100%;text-align:left}
main{display:grid;grid-template-columns:minmax(0,1.15fr) minmax(340px,1fr);gap:20px;padding:16px 20px 80px;align-items:start;max-width:1500px;margin:auto}
@media(max-width:820px){main{grid-template-columns:minmax(0,1fr);padding:12px}}
.card{background:var(--card);border:1px solid var(--line);border-radius:10px;padding:14px 16px}
.card h2{margin:0 0 4px;font-size:18px}a{color:var(--accent)}
.photos{display:grid;grid-template-columns:repeat(auto-fill,minmax(150px,1fr));gap:8px;margin-top:12px}
.photos img{width:100%;height:120px;object-fit:cover;border-radius:7px;cursor:zoom-in;display:block;background:var(--line)}
.text{white-space:pre-wrap;max-height:190px;overflow:auto;border-top:1px solid var(--line);margin-top:12px;padding-top:10px}
fieldset{border:0;padding:0;margin:0 0 16px;min-width:0}legend,label.t{font-weight:600;padding:0;margin-bottom:6px;display:block}
.opts{display:flex;flex-wrap:wrap;gap:6px}.opts button{background:var(--card);color:var(--ink);border:1px solid var(--line);font-weight:400;padding:7px 11px;text-align:left}
.opts button small{display:block;color:var(--muted);font-size:12px}.opts button[aria-pressed=true]{border-color:var(--accent);background:var(--on);box-shadow:inset 0 0 0 1px var(--accent)}
input,textarea{width:100%;padding:8px 10px;border:1px solid var(--line);border-radius:7px;font:inherit;background:#fff;color:var(--ink)}
.row{display:grid;grid-template-columns:2fr 1fr;gap:10px;margin-bottom:16px}.row.even{grid-template-columns:1fr 1fr}
button{font:inherit;border-radius:7px;border:1px solid var(--accent);background:var(--accent);color:#fff;padding:9px 16px;cursor:pointer;font-weight:600}
button.ghost{background:var(--card);color:var(--accent)}button:focus-visible,input:focus-visible,textarea:focus-visible{outline:2px solid var(--accent);outline-offset:1px}
h3{font-size:15px;margin:4px 0 10px;padding-top:14px;border-top:1px solid var(--line)}
.foot{display:flex;gap:10px;align-items:center}#state{flex:1}
#big{position:fixed;inset:0;background:rgba(10,14,18,.92);display:none;z-index:5;align-items:center;justify-content:center}#big.on{display:flex}
#big img{max-width:92vw;max-height:92vh;object-fit:contain}#big button{position:absolute;top:50%;background:rgba(255,255,255,.16);border:0;font-size:24px;padding:14px 18px}
#prev{left:12px}#next{right:12px}#big #close{top:22px;right:12px;font-size:16px;padding:8px 14px}
</style></head><body>
<header><h1>Flats to fill in</h1><span class="muted small" id="count"></span></header>
<nav id="nav" aria-label="Flats"></nav>
<main><section class="card" id="flat"></section><section class="card" id="form"></section></main>
<div id="big" role="dialog" aria-label="Photo"><button id="prev" aria-label="Previous photo">&lsaquo;</button><img alt=""><button id="next" aria-label="Next photo">&rsaquo;</button><button id="close">Close</button></div>
<script>
const START=__START__;let rest=false,F=[],A={},at=0,shot=0;
const NS=['unsure','Not sure'];
const AGE=[['old_tbilisi','Old Tbilisi house','before 1945'],['soviet','Soviet block','1945\\u20131991'],['1992_1999','1992\\u20131999'],['2000_2012','2000\\u20132012'],['2013_2019','2013\\u20132019'],['2020','2020 or later'],NS];
const QUALITY=[['poor','Poor','badly built, cheap or run-down'],['economy','Economy','simple, cheap materials'],['comfort','Normal','ordinary or good, not luxury'],['premium','Luxury','top class, security, top materials'],NS];
const COND=[['black_frame','Black frame','bare walls'],['white_frame','White or green frame','plaster, wiring, no finish'],['in_progress','Renovation not finished'],['ruined','Ruined','cracks, damaged ceilings'],['needs_full_renovation','Needs full renovation'],['old_livable','Old but livable'],['standard','Ordinary renovation','plain or a bit dated'],['modern','Modern','recent, nothing worn'],['premium','Luxury','designer, top materials'],NS];
const YN=[['yes','Yes'],['no','No'],NS];
const FIRST=[['bright','Bright'],['normal','Normal'],['dark','Dark'],['own_garden','Own yard or garden'],['italian_yard','In an old Italian yard'],['low_quality','Small windows, bars, low ceiling'],NS];
const WUB=[['worse','Worse'],['usual','Usual'],['better','Better'],NS];
const SPECIAL=[['duplex','Two levels (duplex)'],['attic','Attic, sloped ceilings'],['half_basement','Half-basement'],['extension','Part was built on later'],['whole_floor','Takes the whole floor'],['none','None of these']];
const $=(t,p={},...k)=>{const e=Object.assign(document.createElement(t),p);for(const x of k)e.append(x);return e};
const started=a=>a&&Object.keys(a).some(k=>!['saved','done'].includes(k));
function nav(){const n=document.getElementById('nav');n.replaceChildren($('i',{className:'small muted',textContent:'Start with these '+START}));
 F.forEach((f,i)=>{if(i===START)n.append($('button',{className:'more',textContent:rest||at>=START?'Then these, if you have time:':'Show the other '+(F.length-START)+', if you have time',onclick:()=>{rest=!rest;nav()}}));if(i>=START&&!rest&&at<START)return;const a=A[f.key];
  const b=$('button',{textContent:i+1,title:f.key,onclick:()=>go(i)});b.className=(a&&a.done?'done':started(a)?'some':'')+(i===at?' here':'');n.append(b)});
 const d=F.filter(f=>A[f.key]&&A[f.key].done).length;document.getElementById('count').textContent=d+' of '+F.length+' done. Answers save by themselves. Skip anything you are not sure of.'}
let timer,queue=Promise.resolve();
function keep(k,v){const key=F[at].key,a=A[key]=A[key]||{};if(v===''||v===null||(Array.isArray(v)&&!v.length))delete a[k];else a[k]=v;send(key)}
function send(key){const s=document.getElementById('state');if(s)s.textContent='Saving\\u2026';const body=JSON.stringify({key,facts:A[key]});
 queue=queue.then(()=>fetch('/save',{method:'POST',headers:{'Content-Type':'application/json'},body})).then(r=>{if(!r.ok)throw 0;const s=document.getElementById('state');if(s)s.textContent='Saved'})
 .catch(()=>{const s=document.getElementById('state');if(s)s.textContent='Not saved: the page lost its connection. Reload and try again.'});nav()}
function choice(title,k,opts,many){const box=$('div',{className:'opts'});const cur=()=>(A[F[at].key]||{})[k];
 const draw=()=>{[...box.children].forEach(b=>b.setAttribute('aria-pressed',many?(cur()||[]).includes(b.dataset.v):cur()===b.dataset.v))};
 for(const [v,t,h] of opts){const b=$('button',{type:'button',textContent:t});b.dataset.v=v;if(h)b.append($('small',{textContent:h}));
  b.onclick=()=>{if(many){let l=(cur()||[]).slice();if(l.includes(v))l=l.filter(x=>x!==v);else l=v==='none'?['none']:l.filter(x=>x!=='none').concat(v);keep(k,l)}else keep(k,cur()===v?null:v);draw()};box.append(b)}
 draw();return $('fieldset',{},$('legend',{textContent:title}),box)}
function field(title,k,start,area){const a=A[F[at].key]||{};const i=$(area?'textarea':'input',{value:a[k]??start??'',id:'f_'+k});if(area)i.rows=3;
 i.oninput=()=>{clearTimeout(timer);const at0=at;timer=setTimeout(()=>{if(at===at0)keep(k,i.value.trim())},500)};i.onchange=()=>{clearTimeout(timer);keep(k,i.value.trim())};
 return $('div',{},$('label',{className:'t',textContent:title,htmlFor:'f_'+k}),i)}
function go(i){if(document.activeElement)document.activeElement.blur();at=Math.max(0,Math.min(F.length-1,i));const f=F[at];
 const L=document.getElementById('flat'),R=document.getElementById('form');
 const g=$('div',{className:'photos'});f.photos.forEach((p,n)=>g.append($('img',{src:'/photo/'+f.key+'/'+p,alt:'Photo '+(n+1),loading:'lazy',onclick:()=>big(n)})));
 L.replaceChildren($('h2',{},(at+1)+'. ',$('a',{href:f.url,target:'_blank',rel:'noopener',textContent:f.key+', open the ad'})),
  $('div',{className:'muted',textContent:[f.neighbourhood,f.street,f.area+' m\\u00b2',f.rooms&&f.rooms+' rooms','floor '+f.floor+' of '+f.total_floors].filter(Boolean).join(' \\u00b7 ')}),g,
  $('div',{className:'text small',textContent:f.text||'No description in the ad.'}));
 const next=$('button',{textContent:at<F.length-1?'Done, next flat':'Done',onclick:()=>{const a=A[f.key]=A[f.key]||{};a.done=true;send(f.key);if(at<F.length-1)go(at+1)}});
 R.replaceChildren(choice('When was the building built?','age',AGE),choice('How good is the building itself?','quality',QUALITY),
  field('Complex or building name','complex_name',f.complex_name),$('div',{style:'height:16px'}),
  $('div',{className:'row'},field('Street','street',f.street),field('House number','house_number','')),
  field('Neighbourhood (correct it if wrong)','neighbourhood',f.neighbourhood),$('div',{style:'height:16px'}),
  $('div',{className:'row even'},field('Floor','floor',f.floor),field('Floors in the building','total_floors',f.total_floors)),
  choice('Is there a lift?','lift',YN),choice('Renovation of the flat','condition',COND),choice('Is there a balcony?','balcony',YN),
  ...(Number((A[f.key]||{}).floor||f.floor)===1?[choice('First floor: what is it like?','first_floor',FIRST)]:[]),
  choice('Anything special? You can pick several','special',SPECIAL,true),
  $('h3',{textContent:'Compared with other flats in this neighbourhood'}),
  choice('The exact spot (street, what is around)','spot',WUB),choice('Light and windows','light',WUB),choice('View','view',WUB),choice('Room layout','layout',WUB),
  field('Anything else that makes it cheaper or more expensive?','notes','',true),$('div',{style:'height:16px'}),
  $('div',{className:'foot'},next,$('span',{id:'state',className:'muted small',ariaLive:'polite'})));
 nav();window.scrollTo(0,0);history.replaceState(null,'','#'+f.key)}
const B=document.getElementById('big');
function big(n){const p=F[at].photos;shot=(n+p.length)%p.length;B.querySelector('img').src='/photo/'+F[at].key+'/'+p[shot];B.classList.add('on')}
document.getElementById('prev').onclick=()=>big(shot-1);document.getElementById('next').onclick=()=>big(shot+1);document.getElementById('close').onclick=()=>B.classList.remove('on');
B.onclick=e=>{if(e.target===B)B.classList.remove('on')};
addEventListener('keydown',e=>{if(!B.classList.contains('on'))return;if(e.key==='Escape')B.classList.remove('on');if(e.key==='ArrowLeft')big(shot-1);if(e.key==='ArrowRight')big(shot+1)});
fetch('/flats').then(r=>r.json()).then(d=>{F=d.flats;A=d.answers;const h=F.findIndex(f=>'#'+f.key===location.hash),u=F.findIndex(f=>!(A[f.key]&&A[f.key].done));go(h>=0?h:Math.max(0,u))});
</script></body></html>"""


class Handler(BaseHTTPRequestHandler):
    def send(self, body, kind="application/json", status=200):
        body = body if isinstance(body, bytes) else body.encode()
        self.send_response(status)
        self.send_header("Content-Type", kind + ("" if kind.startswith("image") else "; charset=utf-8"))
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def local(self):
        """Only this computer's own page may read or save."""
        hosts = {f"localhost:{PORT}", f"127.0.0.1:{PORT}"}
        origin = self.headers.get("Origin")
        return self.headers.get("Host") in hosts and (not origin or origin.split("//")[-1] in hosts)

    def do_GET(self):
        if not self.local():
            return self.send("{}", status=403)
        photo = re.fullmatch(r"/photo/(apt_\d{3})/(\d+\.(?:webp|jpg))", self.path)
        if photo and (PHOTOS / photo[1] / photo[2]).is_file():
            path = PHOTOS / photo[1] / photo[2]
            return self.send(path.read_bytes(), TYPES[path.suffix])
        if self.path == "/flats":
            return self.send(json.dumps({"flats": FLATS, "answers": answers()}, ensure_ascii=False))
        if self.path == "/":
            return self.send(PAGE.replace("__START__", str(START)), "text/html")
        self.send("{}", status=404)

    def do_POST(self):
        if self.path != "/save" or not self.local() or self.headers.get("Content-Type") != "application/json":
            return self.send("{}", status=403)
        size = int(self.headers.get("Content-Length") or 0)
        got = json.loads(self.rfile.read(size)) if 0 < size < 50_000 else {}
        facts = got.get("facts")
        if got.get("key") not in KEYS or not isinstance(facts, dict):
            return self.send("{}", status=400)
        save(got["key"], {k: v for k, v in facts.items() if k in FIELDS})
        self.send('{"ok": true}')

    def log_message(self, *args):
        pass


FLATS = flats()
KEYS = {f["key"] for f in FLATS}

if __name__ == "__main__":
    print(f"{len(FLATS)} flats: http://localhost:{PORT}", flush=True)
    ThreadingHTTPServer(("127.0.0.1", PORT), Handler).serve_forever()

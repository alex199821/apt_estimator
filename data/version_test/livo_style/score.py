"""Totals only: the program today against the Livo-style appraisal, on the 112 and the 50. Names no set-aside flat."""
import json,math,random,statistics as st,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[3]; HERE=Path(__file__).parent; sys.path[:0]=[str(ROOT/'data/version_test/three_tests'),str(ROOT/'src')]
from common3 import now,load
B={b['blind_key']:b['bank']['usd'] for b in json.load(open(ROOT/'data/bank_valuations.json'))['apartments']}
def line(e): a=[abs(x) for x in e]; n=len(a); c=lambda t:sum(x<=t+1e-6 for x in a); return f"{c(5):3d} ({100*c(5)/n:.0f}%) {c(10):3d} ({100*c(10)/n:.0f}%) {c(20):3d} ({100*c(20)/n:.0f}%)  median {st.median(a):.1f}  mean {st.mean(a):.1f}  lean {st.median(e):+.1f}"
for name,runs,f in (('112',now(),'values_112.json'),('50',[r for r in load('2026-12-13_1646_holdout') if 121<=int(r['key'][4:])<=170],'values_50.json')):
    V=json.load(open(HERE/f)); R=[r for r in runs if r.get('error_pct') is not None and r['key'] in V]; bk=[B[r['key']] for r in R]
    o=[r['estimate'] for r in R]; v=[V[r['key']]['value'] for r in R]; err=lambda p:[(a/b-1)*100 for a,b in zip(p,bk)]
    print(f'== {name}: {len(R)} flats of {len(runs)}   within 5 / 10 / 20%'); print('program today      ',line(err(o))); print('Livo-style         ',line(err(v)))
    for w in (.25,.5): print(f'mix, {w:.0%} Livo-style',line(err([math.exp((1-w)*math.log(a)+w*math.log(b)) for a,b in zip(o,v)])))
    d=[abs(a)-abs(b) for a,b in zip(err(v),err(o))]; rnd=random.Random(1); z=sorted(st.mean(rnd.choices(d,k=len(d))) for _ in range(5000)); print(f'Livo-style against program: mean miss {st.mean(d):+.1f} (95% {z[125]:+.1f} to {z[4875]:+.1f}); closer to the bank on {sum(x<0 for x in d)}, farther on {sum(x>0 for x in d)}')

"""Prices of the 112 with and without the side-by-side comparison. The rule was written down before the full run:

1. From the comparables only (never the bank): how much more per m2 does a comparable ask for each step it was judged
   better than our flat, after size, floor and building are evened out? (one slope for all flats, each flat's own level)
2. For each flat: what the side-by-side answers say its renovation is worth against those comparables, less what our
   labels already say for the same comparables. That difference moves the median's level (MAIN: in full).
3. The AI appraiser's share (25%) is not changed. Flats without answers (frames) keep today's price.
"""
import sys,json,math,random,statistics as st
from pathlib import Path
ROOT=Path(__file__).resolve().parents[3]; sys.path[:0]=[str(ROOT/'data/version_test/three_tests'),str(ROOT/'src')]
from common3 import now,E
A=json.load(open(Path(__file__).with_name('answers.json')))
R=now(); assert len(R)==112
def pairs(r):
    out=[]; C={str(c['id']):c for c in r['comparable_list']}
    for i,v in A.get(r['key'],{}).items():
        if i not in C: continue
        c=C[i]; ask=c['ask_usd_m2']; gap=E.RENOVATION_USD_M2[r['inputs']['condition']]-E.RENOVATION_USD_M2[c['condition']]
        out.append(dict(b=v['better'],v=v,label=math.log((ask+gap)/ask),plain=math.log(c['adjusted_usd_m2']*ask/(ask+gap)),cond=c['condition']))
    return out
P={r['key']:pairs(r) for r in R}; P={k:p for k,p in P.items() if len(p)>=5}
def slope(keys,f=lambda x:x['b']):
    n=d=0
    for k in keys:
        p=P[k]; mb=st.mean(f(x) for x in p); my=st.mean(x['plain'] for x in p)
        for x in p: n+=(f(x)-mb)*(x['plain']-my); d+=(f(x)-mb)**2
    return n/d
def shift(k,b,f=lambda x:x['b']): return st.mean(-b*f(x)-x['label'] for x in P[k])
def errs(s,w=1.0):
    o=[]
    for r in R:
        p=.75 if isinstance(r.get('appraiser'),dict) else 1.0
        o.append(((1+r['error_pct']/100)*math.exp(w*p*s.get(r['key'],0))-1)*100)
    return o
def line(e): a=[abs(x) for x in e]; n=len(a); return f"{100*sum(x<=5 for x in a)/n:.0f} / {100*sum(x<=10 for x in a)/n:.0f} / {100*sum(x<=20 for x in a)/n:.0f}%  median {st.median(a):.1f}  mean {st.mean(a):.2f}  lean {st.mean(e):+.1f}"
def versus(e,base,keys=None):
    d=[abs(a)-abs(b) for r,a,b in zip(R,e,base) if keys is None or r['key'] in keys]; rnd=random.Random(1); b=sorted(st.mean(rnd.choices(d,k=len(d))) for _ in range(5000))
    return f"mean miss {st.mean(d):+.2f} (95% {b[125]:+.2f} to {b[4875]:+.2f}), better by >1 point {sum(x<-1 for x in d)}, worse {sum(x>1 for x in d)}"
if __name__=='__main__':
    base=errs({}); b=slope(P); K=sorted(P)
    print('flats compared',len(P),'pairs',sum(map(len,P.values())),'| one step is worth',f'{100*(math.exp(b)-1):+.1f}% of the asking price')
    s={k:shift(k,b) for k in P}; print('typical move',f"{100*st.median(abs(x) for x in s.values()):.1f}%  average {100*st.mean(s.values()):+.1f}%")
    print(f"{'today':42s}",line(base)); e=errs(s); print(f"{'MAIN: side by side':42s}",line(e),'|',versus(e,base))
    for w in (.25,.5,.75): e=errs(s,w); print(f"{f'  only {w:.0%} of the move':42s}",line(e),'|',versus(e,base))
    m=st.mean(s.values()); c={k:x-m for k,x in s.items()}; e=errs(c); print(f"{'  without its overall shift':42s}",line(e),'|',versus(e,base))
    for w in (.25,.5): e=errs(c,w); print(f"{f'  same, {w:.0%} of the move':42s}",line(e),'|',versus(e,base))
    for lab in ('modern','standard','old_livable'):
        k=[r['key'] for r in R if r['inputs']['condition']==lab and r['key'] in P]; i=[n for n,r in enumerate(R) if r['key'] in k]
        e=errs(s); print(f"  {lab} ({len(k)}): today",line([base[j] for j in i]),'-> with it',line([e[j] for j in i]))
    # does it point at the bank? the move against what was needed, and the same with the moves dealt out at random
    need={r['key']:-math.log(1+r['error_pct']/100) for r in R if r['key'] in P}
    def corr(x,y): mx,my=st.mean(x),st.mean(y); return sum((a-mx)*(b-my) for a,b in zip(x,y))/math.sqrt(sum((a-mx)**2 for a in x)*sum((b-my)**2 for b in y))
    c0=corr([s[k] for k in K],[need[k] for k in K]); rnd=random.Random(2); v=[s[k] for k in K]; h=0
    for _ in range(5000): rnd.shuffle(v); h+=corr(v,[need[k] for k in K])>=c0
    print('its moves against the moves needed: correlation',round(c0,2),'| chance by luck',h/5000)

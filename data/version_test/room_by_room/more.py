"""Looked at AFTER the main result (so a small gain here proves nothing): other ways to use the same answers."""
from score import *
base=errs({}); print(f"{'today':44s}",line(base))
def run(n,s,w=1.): e=errs(s,w); print(f'{n:44s}',line(e),'|',versus(e,base))
def part(*names): return lambda x: (lambda v: st.mean(v) if v else 0.)([x['v'][n] for n in names if x['v'][n] is not None])
need={r['key']:-math.log(1+r['error_pct']/100) for r in R if r['key'] in P}
def corr(s): K=sorted(s); x=[s[k] for k in K]; y=[need[k] for k in K]; mx,my=st.mean(x),st.mean(y); return round(sum((a-mx)*(b-my) for a,b in zip(x,y))/math.sqrt(sum((a-mx)**2 for a in x)*sum((b-my)**2 for b in y)),2)
for n,f in (('kitchen and bathroom only',part('kitchen','bathroom')),('rooms only',part('rooms')),('furniture only',part('furniture')),('kitchen, bathroom, rooms, furniture',part('kitchen','bathroom','rooms','furniture'))):
    b=slope(P,f); s={k:shift(k,b,f) for k in P}; run(f'{n} ({100*(math.exp(b)-1):+.1f}% a step, r {corr(s)})',s)
# priced straight from the 10 compared flats, as an appraiser would
b=slope(P); med={r['key']:st.median(c['adjusted_usd_m2'] for c in r['comparable_list'] if not c['outlier']) for r in R}
s={k:math.log(st.median(math.exp(x['plain']-b*x['b']) for x in P[k])/med[k]) for k in P}; run(f'straight from the compared flats (r {corr(s)})',s); run('  half that, half today',s,.5)
l={k:math.log(st.median(math.exp(x['plain']+x['label']) for x in P[k])/med[k]) for k in P}; run(f'the same 10 flats with today\'s labels (r {corr(l)})',l)
# only flats whose photos the model called clear, and only big moves
s={k:shift(k,b) for k in P}; hi={k:x for k,x in s.items() if st.mean(v['v']['sure']=='high' for v in P[k])>=.5}; run(f'only flats with clear photos ({len(hi)})',hi)
big={k:x for k,x in s.items() if abs(x)>=.04}; run(f'only moves of 4%+ ({len(big)})',big)
B={'apt_077':0}
# the 17 flats where only we are far off
import re; t=open(ROOT/'NEXT_STEPS.md').read(); w=re.findall(r'apt_\d{3}',t[t.index('- The 17:'):t.index('Suggested, in order:')]); w=set(w)
i=[n for n,r in enumerate(R) if r['key'] in w and r['key'] in P]; e=errs(s); print('the 17 flats only we miss:',len(i),'compared | today',line([base[j] for j in i]),'-> with it',line([e[j] for j in i]))
print('  moved the right way',sum((e[j]-base[j])*base[j]<0 for j in i),'of',len(i)); j=[n for n,r in enumerate(R) if abs(r['error_pct'])>10 and r['key'] in P]; print('all misses over 10% moved the right way',sum((e[n]-base[n])*base[n]<0 for n in j),'of',len(j))

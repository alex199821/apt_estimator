# the 112 only: where do our misses come from?
import sys,json,statistics as st,collections
sys.path[:0]=['/Users/macbook/Desktop/apartment-estimator/data/version_test/three_tests']
from common3 import *
B={b['blind_key']:b for b in json.load(open(ROOT+'data/bank_valuations.json'))['apartments'] if not b.get('holdout')}
R=[r for r in now() if r['key'] in B]; assert len(R)==112
def ev(n,X):
    a=[abs(r['error_pct']) for r in X]; l=[r['error_pct'] for r in X]
    if a: print(f'{n:46s} {len(a):3d}  5/10% {100*sum(x<=5 for x in a)/len(a):.0f}/{100*sum(x<=10 for x in a)/len(a):.0f}  median {st.median(a):.1f} mean {st.mean(a):.1f} lean {st.mean(l):+.1f}')
def by(n,f,order=None):
    g=collections.defaultdict(list)
    for r in R: g[f(r)].append(r)
    print('--',n)
    for k in sorted(g,key=str): ev('  '+str(k),g[k])
by('renovation',lambda r:r['inputs']['condition']); by('building',lambda r:r['inputs']['building']); by('photo reading sure?',lambda r:r.get('photo_confidence'))
def ren(r):
    c=[abs(E.RENOVATION_USD_M2[r['inputs']['condition']]-E.RENOVATION_USD_M2[c['condition']])/c['ask_usd_m2'] for c in r['comparable_list'] if not c['outlier'] and c['condition'] in E.RENOVATION_USD_M2]
    m=st.mean(c); return '1 under 10%' if m<.10 else '2 10-20%' if m<.2 else '3 over 20%'
by('average renovation adjustment of its comparables',ren)
by('complex known',lambda r:bool((r.get('complex') or {}).get('applied'))); by('street level known',lambda r:'street n>=20' if (r.get('street_level') or {}).get('listings',0)>=20 else 'thin/none')
by('size',lambda r:'1 <50' if r['area_m2']<50 else '2 50-80' if r['area_m2']<80 else '3 80-130' if r['area_m2']<130 else '4 130+')
by('bank named',lambda r:(B[r['key']]['bank']['name'] or 'not named').split(' (')[0]); by('bank basis',lambda r:B[r['key']]['bank']['basis'])
# misses over 5%: is it us or the bank? (the ask is used only to diagnose, never to price)
M=[r for r in R if abs(r['error_pct'])>5]; c=collections.Counter(); cost=collections.Counter()
for r in M:
    ask=B[r['key']]['price'].get('usd'); 
    if not ask: c['no ask']+=1; continue
    a=ask*.95; o=r['estimate']; b=r['bank_usd']   # what the ask suggests it sells for
    k='ours near the seller, bank far from both' if abs(o/a-1)<=.07 and abs(b/a-1)>.07 else 'bank near the seller, ours far from both' if abs(b/a-1)<=.07 and abs(o/a-1)>.07 else 'in between' if min(o,b)<=a<=max(o,b) else 'all three apart'
    c[k]+=1; cost[k]+=abs(r['error_pct'])
print('-- misses over 5%:',len(M)); 
for k,v in c.most_common(): print(f'   {k}: {v} flats, mean miss {cost[k]/v:.1f}')
# same flat, several full runs: do the runs agree with each other more than with the bank?
import random
print('=====')
m=[abs(r['error_pct']) for r in R if r['inputs']['condition']=='modern']; o=[abs(r['error_pct']) for r in R if r['inputs']['condition']!='modern']
d=st.mean(m)-st.mean(o); z=m+o; rnd=random.Random(1); k=0
for _ in range(20000): rnd.shuffle(z); k+= (st.mean(z[:len(m)])-st.mean(z[len(m):]))>=d
print('modern renovation: mean miss',round(st.mean(m),1),'others',round(st.mean(o),1),'chance of this gap by luck',k/20000)
W=[]
for r in M:
    ask=B[r['key']]['price'].get('usd')
    if ask and abs(r['bank_usd']/(ask*.95)-1)<=.07 and abs(r['estimate']/(ask*.95)-1)>.07: W.append(r)
print('seller and bank agree, we do not:',len(W),'too high',sum(r['error_pct']>0 for r in W),'too low',sum(r['error_pct']<0 for r in W),collections.Counter(r['inputs']['condition'] for r in W))
for r in sorted(W,key=lambda r:-abs(r['error_pct'])): print(r['key'],f"{r['error_pct']:+.1f}",r['inputs']['condition'],r['inputs']['building'],B[r['key']]['url'])
rest=[abs(r['error_pct']) for r in R if r not in W]; n=len(W)
f=lambda t:round(100*(sum(x<=t for x in rest)*112/len(rest))/112)
print('if those flats were as accurate as the other',len(rest),': within 5/10/20%',f(5),f(10),f(20))

import sys,json,math,statistics as st,random
sys.path[:0]=['/Users/macbook/Desktop/apartment-estimator/data/version_test/three_tests']
from common3 import now
L=json.load(open('/private/tmp/claude-501/s/725481541150/scratchpad/ideas/learn_out.json')); F=dict(zip(L['keys'],L['facts model']))
R=[r for r in now() if r['key'] in F]
print({k:v for k,v in R[0]['appraiser'].items() if k not in('comparables','picked','reason')} if isinstance(R[0]['appraiser'],dict) else R[0]['appraiser'])
def ev(n,X):
    a=[abs(r['error_pct']) for r in X]
    if a: print(f'{n:52s} {len(a):3d} flats  5/10/20% {100*sum(x<=5 for x in a)/len(a):.0f}/{100*sum(x<=10 for x in a)/len(a):.0f}/{100*sum(x<=20 for x in a)/len(a):.0f}  median {st.median(a):.1f} mean {st.mean(a):.1f}')
ev('all',R)
for c in ('high','medium','low'): ev('confidence now: '+c,[r for r in R if r['confidence']==c])
def ai(r):
    a=r['appraiser']
    if not isinstance(a,dict): return None
    for k in ('estimate','value_usd','bank_usd','figure','value'): 
        if a.get(k): return a[k]
def sp(r):
    v=sorted(c['adjusted_usd_m2'] for c in r['comparable_list'] if not c['outlier']); n=len(v); return (v[int(n*.75)]-v[int(n*.25)])/st.median(v)
for r in R: r['dm']=abs(math.log(F[r['key']]/r['estimate'])); r['sp']=sp(r); x=ai(r); r['da']=abs(math.log(x/r['estimate'])) if x else None
R2=sorted(R,key=lambda r:r['dm']); n=len(R2)
for a,b,t in ((0,1/3,'closest third'),(1/3,2/3,'middle third'),(2/3,1,'furthest third')): ev('market model agrees: '+t,R2[int(a*n):int(b*n)])
R2=sorted(R,key=lambda r:r['sp'])
for a,b,t in ((0,1/3,'tightest third'),(1/3,2/3,'middle third'),(2/3,1,'widest third')): ev('spread of comparables: '+t,R2[int(a*n):int(b*n)])
if R[0]['da'] is not None:
    X=sorted([r for r in R if r['da'] is not None],key=lambda r:r['da']); m=len(X)
    for a,b,t in ((0,1/3,'closest third'),(1/3,2/3,'middle third'),(2/3,1,'furthest third')): ev('AI appraiser agrees: '+t,X[int(a*m):int(b*m)])
for r in R: r['score']=None
rk=lambda k: {r['key']:i/n for i,r in enumerate(sorted(R,key=lambda r:r[k] if r[k] is not None else 9))}
A,Bb=rk('dm'),rk('sp'); Cc=rk('da') if R[0]['da'] is not None else A
for r in R: r['score']=A[r['key']]+Bb[r['key']]+Cc[r['key']]+{'high':0,'medium':.5,'low':1}[r['confidence']]
X=sorted(R,key=lambda r:r['score'])
for a,b,t in ((0,.2,'best fifth'),(0,.3,'best 30%'),(0,.5,'best half'),(.5,1,'worst half')): ev('all signs together: '+t,X[int(a*n):int(b*n)])

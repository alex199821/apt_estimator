from gap import *
import math
sys.path.insert(0,ROOT+'scripts'); import replay as P
from apartment_estimator import complexes as CX, tools, streets
# 1) the 112: how much increase does each flat get in all, and which way does it miss?
def ups(r):
    i=r['inputs']; b='new' if r.get('building_from_complex') not in(None,'None') else i['building']
    cl=E.CLASS_FACTOR.get(r.get('building_class'),1) if b=='new' else 1
    ren=1+150/r['neighbourhood_level_usd_m2'] if i['condition']=='premium' else 1
    return max(cl,1),max(loc(r),1),ren
rows=[(r['key'],*[round(x,3) for x in ups(r)],round(math.prod(ups(r)),3),r['error_pct'],bool((r.get('complex') or {}).get('applied'))) for r in R]
for lo,hi in((1,1.0001),(1.0001,1.05),(1.05,1.1),(1.1,1.2),(1.2,9)):
    z=[x for x in rows if lo<=x[4]<hi]; print(f'112, increase {lo:.2f}-{hi:.2f}: n={len(z)}',('lean %+.1f mean miss %.1f'%(st.median(x[5] for x in z),st.mean(abs(x[5]) for x in z))) if z else '')
for x in sorted(rows,key=lambda x:-x[4])[:10]: print('  ',x)
# 2) market: ads in complexes that get the increase, with a class read from photos
T=CX.table()['complexes']; era=tools.era_cache(); U=P.crawl(); idx={int(x['id']):(u,x) for u,v in U.items() for x in v}
import re
skip={int(x) for x in re.findall(r'\b\d{7,9}\b',json.dumps(list(B.values())))}
n=collections.Counter(); out=[]
for key,c in T.items():
    rr=CX._once([q for q in c['listings'] if q[7]])
    if len(rr)<3 or st.median(q[7] for q in rr)<CX.COMPLEX_PREMIUM: continue
    n['complexes']+=1
    for q in rr:
        lid=int(q[0]); n['ads']+=1
        if lid not in idx or lid in skip: continue
        u,x=idx[lid]; h=era.get(lid) or era.get(str(lid)); n['with class']+=bool(h)
        out.append((key,c['name'],lid,u,x,h))
print(dict(n), collections.Counter((o[5] or {}).get('building_class') for o in out))
print('--- market ads in increased complexes: priced with both increases, or the complex alone')
CLS={'new':'modern','old':'old_livable','white':'white_frame','black':'black_frame'}
res=[]
for key,name,lid,u,x,h in out:
    cl=(h or {}).get('building_class')
    cond=E.condition_of(x)
    if cond not in CLS or not x.get('floor') or not x.get('total_floors'): continue
    s=dict(area=x['area'],floor=x['floor'],total_floors=x['total_floors'],building='new',condition=CLS[cond],rooms=x.get('room'),bedrooms=x.get('bedroom'),urban_id=u,street_id=x.get('street_id'),complex_name=name,
        exclude_ids={lid}|{y['id'] for y in U[u] if abs(y['area']-x['area'])<=1.5 and y.get('floor')==x['floor'] and y['id']!=lid},own_listings=[x] if 'own_listings' in E.Subject.__dataclass_fields__ else [])
    try:
        pr={}
        for tag,c in(('both',cl if cl in('economy','comfort','business','premium') else None),('complex only',None)):
            q=E.estimate(P.search(u,x['area']),E.Subject(**s,building_class=c))
            if not q.get('ok') or not (q['complex'] or {}).get('applied'): raise LookupError
            pr[tag]=q['asking_level_usd_m2']
        res.append((cl,pr['both'],pr['complex only'],E.usd(x)[1],name,lid))
    except Exception: continue
def show(z,t):
    if not z: return
    for j,l in((1,'both increases'),(2,'complex alone ')):
        e=[(r[j]/r[3]-1)*100 for r in z]; print(f'{t:26s} n={len(z):3d} {l}: lean {st.median(e):+.1f}  median miss {st.median(abs(v) for v in e):.1f}  mean {st.mean(abs(v) for v in e):.1f}')
show([r for r in res if r[0]=='premium'],'photos say premium'); show([r for r in res if r[0]=='business'],'photos say business'); show([r for r in res if r[0] in('premium','business')],'both'); show(res,'all ads of these complexes')
print('distinct complexes, premium/business:',len({r[4] for r in res if r[0] in('premium','business')}))
import pickle; pickle.dump(res,open(S+'lux.pkl','wb'))

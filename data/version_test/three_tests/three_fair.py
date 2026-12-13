import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from three import *
sys.path.insert(0,ROOT+'scripts'); import replay as P
from collections import defaultdict
day=dt.datetime(2026,12,13); R=now()
print('A) same 112, each version moved by its own best constant (removes an overall shift)')
def centre(e):
    k=st.median(1+x/100 for x in e); return [((1+x/100)/k-1)*100 for x in e]
for n,f in V.items(): e=errs(R,f,day); print(f'{n:38s} lean {st.median(e):+.1f}',line(centre(e)))
print('B) earlier full run 2026-12-12_1635 and 2026-12-11_2331')
for run in ('2026-12-12_1635','2026-12-11_2331'):
    Q=[r for r in load(run) if r.get('error_pct') is not None and r.get('comparable_list') and int(r['key'].split('_')[1])<=120 and r['inputs']['condition'] in E.RENOVATION_USD_M2]
    print(run,len(Q))
    for n,f in V.items(): print(f'  {n:38s}',line(errs(Q,f,dt.datetime.fromisoformat(run[:10]))))
print('C) ordinary market ads priced from their neighbours, compared with their own asking price')
bank=json.load(open(ROOT+'data/bank_valuations.json')); txt=json.dumps(bank)
import re; skip={int(x) for x in re.findall(r'\b\d{7,9}\b',txt)}
L=P.crawl(); allx=[(u,x) for u,xs in L.items() for x in xs if x.get('condition_id') in P.myhome.CONDITIONS and int(x['id']) not in skip and x.get('floor') and x.get('total_floors') and x.get('status_id') in (1,2) and not x.get('price_from')]
rnd=random.Random(7); rnd.shuffle(allx); res=defaultdict(list); cday=dt.datetime(2026,12,10,23); used=0
CLS={'new':'modern','old':'old_livable','white':'white_frame','black':'black_frame'}
for u,x in allx:
    if used>=3000: break
    cond=E.condition_of(x)
    if cond not in CLS: continue
    b='old' if x['status_id']==1 else 'new'
    s=E.Subject(area=x['area'],floor=x['floor'],total_floors=x['total_floors'],building=b,condition=CLS[cond],rooms=x.get('room'),bedrooms=x.get('bedroom'),urban_id=u,street_id=None,
        exclude_ids={x['id']}|{y['id'] for y in L[u] if y['id']!=x['id'] and y.get('street_id')==x.get('street_id') and abs(y['area']-x['area'])<=1.5 and y.get('floor')==x['floor']})
    try: r=E.estimate(P.search(u,x['area']),s)
    except Exception as ex: res['fail'].append(repr(ex)[:80]); continue
    if not r.get('ok') or r['comparables_used']<8: continue
    row=dict(inputs=dict(area=x['area'],building=b,condition=CLS[cond]),comparable_list=r['comparables'],street_level=None,complex=None)
    C=comps(row,cday); truth=E.usd(x)[1]; used+=1
    for n,f in V.items(): res[n].append((f(C)/truth-1)*100)
print(used,'ads; failed',len(res['fail']),res['fail'][:1])
base=res['today: median of all']
keep=[i for i,e in enumerate(base) if abs(e)<60]
bc=centre([base[i] for i in keep])
for n in V:
    e=centre([res[n][i] for i in keep]); d=[abs(a)-abs(b) for a,b in zip(e,bc)]
    se=st.pstdev(d)/len(d)**.5; print(f'{n:38s}',line(e),f'{st.mean(d):+.2f} ±{1.96*se:.2f}')

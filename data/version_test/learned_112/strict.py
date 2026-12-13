"""The 112 only: the stricter renovation reading (it rates like the user) in the price, on one frozen market, no AI appraiser."""
import sys,json,statistics as st,collections,random
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0,'scripts'); sys.argv=['x']; import hand_facts_test as T
from apartment_estimator import estimate as E
T.freeze_market(); rows={}
for run in T.RUNS:
    for l in open(f'data/blind_results/{run}.jsonl'):
        r=json.loads(l)
        if r.get('inputs') and r.get('error_pct') is not None and int(r['key'][4:])<=120: rows[r['key']]=r
bank={b['blind_key']:b for b in json.load(open('data/bank_valuations.json'))['apartments'] if b.get('blind_key')}
G=json.load(open('data/photo_grades_subjects.json')); A=json.load(open('data/hand_facts_112.json'))
strict={k:collections.Counter(v['level'] for v in x).most_common(1)[0] for k,x in G.items() if k in rows}
def price(k,args):
    own=list(dict.fromkeys(int(i) for i in [bank[k]['id'],*bank[k].get('duplicate_listings',[]),*(rows[k].get('same_flat_listings') or [])] if str(i).isdigit()))
    _,r=T.tools.estimate_price.func(**args,exclude_listing_ids=own); return (r['bank_appraisal']/bank[k]['bank']['usd']-1)*100 if r.get('ok') else None
base={k:{**r['inputs'],'poor_build':bool(r['inputs'].get('poor_build'))} for k,r in rows.items()}
def run(change):
    with ThreadPoolExecutor(8) as p: return dict(zip(rows,p.map(lambda k: price(k,change(k,base[k])),rows)))
def s(d,keys=None):
    e=[abs(v) for k,v in d.items() if v is not None and (keys is None or k in keys)]; n=len(e)
    return f"n={n} 5/10/20%: "+' '.join(f'{sum(x<=t+1e-6 for x in e)/n:.0%}' for t in (5,10,20))+f" mean {st.mean(e):.2f} median {st.median(e):.1f}"
ours=run(lambda k,a:a); print('today                    ',s(ours))
agree=[(A[k]['condition'],strict[k][0]) for k in A if k in strict and A[k].get('condition')]; print('strict reading = yours on',sum(a=={'basic':'standard'}.get(b,b) for a,b in agree),'of',len(agree),'| ours = yours on',sum(A[k]['condition']==base[k]['condition'] for k in A if k in strict and A[k].get('condition')))
down=[k for k in rows if base[k]['condition']=='modern' and k in strict and strict[k][0]=='basic' and strict[k][1]>=2]
seen=[k for k in down if k in A]; unseen=[k for k in down if k not in A]
print('modern -> ordinary:',len(down),'flats; filled in by you',len(seen),'lean %+.1f'%st.mean(ours[k] for k in seen),'| not yet filled in',len(unseen),'lean %+.1f'%st.mean(ours[k] for k in unseen))
keep=E.RENOVATION_USD_M2['standard']
for usd in (-25,-50,-75,-100):
    # only the re-read flats move; the flats already "standard" keep today's value
    f=1
    def ch(k,a,usd=usd): return {**a,'condition':'standard'} if k in down else a
    E.RENOVATION_USD_M2['standard']=usd; d={**ours,**{k:price(k,ch(k,base[k])) for k in down}}; E.RENOVATION_USD_M2['standard']=keep
    print(f'ordinary {usd:+d} $/m2          ',s(d),'| the 8 you filled:' ,s(d,seen)[-24:],'| the others:',s(d,unseen)[-24:])
other={k:{'basic':'standard'}.get(strict[k][0],strict[k][0]) for k in strict if strict[k][1]>=2}
d=run(lambda k,a:{**a,'condition':other[k]} if k in other else a); print('every level re-read       ',s(d))
print('today, the two groups:',s(ours,seen),'|',s(ours,unseen))
json.dump({'ours':ours},open('data/version_test/learned_112/ours.json','w'))

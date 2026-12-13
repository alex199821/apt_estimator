import sys,json,gzip,math,re,statistics as st,numpy as np,random
from collections import defaultdict
ROOT='/Users/macbook/Desktop/apartment-estimator/'
sys.path[:0]=[ROOT+'scripts',ROOT+'src',ROOT+'data/version_test/three_tests']
import os; os.chdir(ROOT)
import replay as P
from apartment_estimator import estimate as E, myhome
from common3 import now
from sklearn.ensemble import HistGradientBoostingRegressor as HGB
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.decomposition import TruncatedSVD
from sklearn.model_selection import GroupKFold
raw=json.load(gzip.open('data/market_full.json.gz'))['listings']
skip={int(x) for x in re.findall(r'\b\d{7,9}\b',open('data/bank_valuations.json').read())}
clean=lambda t: re.sub(r'\d[\d,.\s]*\s*(\$|usd|gel|₾|dollars?|lari|thousand|k\b)|(\$|usd|₾)\s*\d[\d,.\s]*',' ',(t or '').lower())
def drop_nums(t): return re.sub(r'\d{3,}',' ',clean(t))
seen=set(); M=[]
for x in raw:
    if int(x['id']) in skip or not x.get('usd_m2') or not 300<x['usd_m2']<9000 or x.get('price_from') or (x.get('floor') or 0)<=0 or not x.get('area') or x.get('status_id') not in (1,2) or not x.get('condition_id'): continue
    k=(x['urban_id'],x['street_id'],round(x['area']),x['floor'],x['total_floors'])
    if k in seen: continue
    seen.add(k); M.append(x)
B={b['blind_key']:b for b in json.load(open('data/bank_valuations.json'))['apartments'] if not b.get('holdout')}
# no market ad that looks like one of the 112
sig={(round(b['apartment'].get('area_m2') or b['apartment'].get('area') or 0),b['apartment'].get('floor')) for b in B.values()}
R=[r for r in now() if r['key'] in B]; rr={r['key']:r for r in R}
rows={}
for run in ('2026-12-13_0215','2026-12-13_0242','2026-12-13_0250','2026-12-13_0251','2026-12-13_0345'):
    for q in P.rows(run): rows[q['key']]=q
R=[r for r in R if r['key'] in rows]
same=set()
for r in R:
    s=rows[r['key']]['subject']; same.add((rows[r['key']]['urban'],s.get('street_id'),round(s['area']),s['floor']))
M=[x for x in M if not any((x['urban_id'],x['street_id'],a,x['floor']) in same for a in (round(x['area'])-1,round(x['area']),round(x['area'])+1))]
print('market ads',len(M),'| test flats',len(R))
def num(v):
    try: return float(str(v).split()[0])
    except Exception: return np.nan
y=np.array([math.log(x['usd_m2']) for x in M])
cell=defaultdict(list)
for i,x in enumerate(M): cell[(x['urban_id'],x['status_id'],x['condition_id'])].append(y[i])
hood=defaultdict(list)
for i,x in enumerate(M): hood[x['urban_id']].append(y[i])
cm=lambda u,s,c: st.median(cell[(u,s,c)]) if len(cell.get((u,s,c),[]))>=5 else (st.median(hood[u]) if hood.get(u) else float(np.median(y)))
resid=np.array([y[i]-cm(x['urban_id'],x['status_id'],x['condition_id']) for i,x in enumerate(M)])
ks=[(x['urban_id'],x['street_id']) for x in M]; kb=[(x['urban_id'],x['street_id'],x['total_floors'],x['status_id']) for x in M]; kp=[x['project_id'] or ('none',i) for i,x in enumerate(M)]
def fit(idx):
    T=[]
    for K in (ks,kb,kp):
        s=defaultdict(float); n=defaultdict(int)
        for i in idx: s[K[i]]+=resid[i]; n[K[i]]+=1
        T.append((s,n))
    return T
def enc(T,keys,own=0.,has=0):
    o=[]
    for (s,n),k,sh in zip(T,keys,(5,3,3)):
        nn=n.get(k,0)-has; o+= [(s.get(k,0)-own)/(nn+sh) if nn>0 else 0., math.log1p(max(nn,0))]
    return o
def feats(u,s,c,a,f,tf,room,bed): 
    tf=tf or np.nan; return [u,s,c,math.log(a),f,tf,f/tf if tf==tf else np.nan,float(f==1),float(f==tf),num(room),num(bed),cm(u,s,c)]
F=np.array([feats(x['urban_id'],x['status_id'],x['condition_id'],x['area'],x['floor'],x['total_floors'],x['room'],x['bedroom']) for x in M],float)
texts=[drop_nums(x.get('text')) for x in M]
groups=[hash((x['urban_id'],x['street_id'],x['total_floors'],x['floor'])) for x in M]
def train(X,t): return HGB(loss='absolute_error',max_iter=500,learning_rate=.05,max_leaf_nodes=63,min_samples_leaf=20,l2_regularization=1.,categorical_features=[0,1,2],max_features=.7,early_stopping=False,random_state=1).fit(X,t)
def text_model(idx):
    v=TfidfVectorizer(min_df=20,max_features=20000,ngram_range=(1,2),sublinear_tf=True,token_pattern=r'(?u)\b[^\W\d]{3,}\b'); X=v.fit_transform([texts[i] for i in idx]); d=TruncatedSVD(60,random_state=1).fit(X); return lambda t:d.transform(v.transform(t))
COND={'modern':1,'premium':1,'new':1,'standard':1,'old_livable':2,'old':2,'needs_full_renovation':4,'ruined':4,'in_progress':3,'white_frame':5,'white':5,'black_frame':6,'black':6,'green_frame':7}
def stats(e): a=np.abs(e); return f'within 5/10/20% {100*np.mean(a<=5):.0f}/{100*np.mean(a<=10):.0f}/{100*np.mean(a<=20):.0f}  median {np.median(a):.1f}  mean {a.mean():.2f}  lean {np.median(e):+.1f}'
if __name__=='__main__':
    gk=list(GroupKFold(5).split(F,y,groups)); pa=np.zeros(len(M)); pt=np.zeros(len(M))
    for tr,te in gk:
        T=fit(tr); tm=text_model(tr)
        A=np.array([list(F[i])+enc(T,(ks[i],kb[i],kp[i]),resid[i],1) for i in tr]); Bx=np.array([list(F[i])+enc(T,(ks[i],kb[i],kp[i])) for i in te])
        pa[te]=train(A,y[tr]).predict(Bx)
        pt[te]=train(np.hstack([A,tm([texts[i] for i in tr])]),y[tr]).predict(np.hstack([Bx,tm([texts[i] for i in te])]))
    print('market ads, unseen: facts only      ',stats((np.exp(pa-y)-1)*100)); print('market ads, unseen: facts + ad text',stats((np.exp(pt-y)-1)*100))
    al=list(range(len(M))); T=fit(al); tm=text_model(al)
    A=np.array([list(F[i])+enc(T,(ks[i],kb[i],kp[i]),resid[i],1) for i in al]); TX=tm(texts)
    m1=train(A,y); m2=train(np.hstack([A,TX]),y)
    Q=[];tx=[]
    for r in R:
        q=rows[r['key']]; s=q['subject']; b=2 if s['building']=='new' else 1; u=q['urban']
        Q.append(feats(u,b,COND.get(s['condition'],2),s['area'],s['floor'],s.get('total_floors'),s.get('rooms'),s.get('bedrooms'))+enc(T,((u,s.get('street_id')),(u,s.get('street_id'),s.get('total_floors'),b),None)))
        d=B[r['key']]['description_blind']; tx.append(drop_nums(d.get('en') if isinstance(d,dict) else d))
    Q=np.array(Q,float); g1=m1.predict(Q); g2=m2.predict(np.hstack([Q,tm(tx)]))
    ar=np.array([rows[r['key']]['subject']['area'] for r in R]); bk=np.array([r['bank_usd'] for r in R],float); ours=np.array([r['estimate'] for r in R],float)
    def ev(n,p): print(f'{n:44s}',stats((p/bk-1)*100))
    ev('ours today',ours)
    out={}
    for n,g in (('facts model',g1),('facts+text model',g2)):
        p=np.exp(g)*ar*.94; ev(n+' alone',p); out[n]=p.tolist()
        for w in (.15,.25,.35,.5): ev(f'  ours + {w:.0%} {n}',np.exp((1-w)*np.log(ours)+w*np.log(p)))
    c=np.corrcoef(np.log(p/ours),np.log(bk/ours))[0,1]; print('does its shift point at the bank? corr',round(c,2))
    json.dump(dict(keys=[r['key'] for r in R],bank=bk.tolist(),ours=ours.tolist(),**out),open(os.path.dirname(os.path.abspath(sys.argv[0]))+'/learn_out.json','w'))

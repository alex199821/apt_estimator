import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from three import *
# The 50 set-aside flats: totals only, never a single flat (the user asked for this run on 13 Dec 2026).
H={r['key']:r for r in load('2026-12-13_0359_holdout')}
x=[json.loads(l) for l in open(S+'versions_out/apartment-estimator_check.jsonl')][0]; H[x['key']]=x
H=[r for r in H.values() if r.get('error_pct') is not None]; R=now(); day=dt.datetime(2026,12,13)
print(len(H),'and',len(R)); bh=errs(H,med,day); br=errs(R,med,day)
def ci(d):
    rnd=random.Random(1); b=sorted(st.mean(rnd.choices(d,k=len(d))) for _ in range(4000)); return f'{st.mean(d):+.2f} [{b[100]:+.2f},{b[3900]:+.2f}]'
tot={}
for n,f in V.items():
    e=errs(H,f,day); g=errs(R,f,day); d=[abs(a)-abs(b) for a,b in zip(e,bh)]; k=[abs(a)-abs(b) for a,b in zip(g,br)]
    c=[sum(abs(x)<=t+1e-6 for x in e) for t in (5,10,20)]; tot[n]=d
    print(f'{n:38s} 50: {c} {line(e)} {ci(d)} better/worse {sum(x<-1 for x in d)}/{sum(x>1 for x in d)} | 112: {line(g)} | both {ci(d+k)} {[round(100*sum(abs(x)<=t+1e-6 for x in e+g)/162) for t in (5,10,20)]}')
# luck: if a version's changes had random signs, how often would the best of 15 look this good or better?
best=min(st.mean(d) for d in tot.values()); rnd=random.Random(3); hit=0; N=4000; ds=list(tot.values())[1:]
for _ in range(N):
    s=[rnd.choice((-1,1)) for _ in H]; hit+=min(st.mean(a*b for a,b in zip(s,d)) for d in ds)<=best
print('best mean change',round(best,2),'chance of that by luck among 15:',round(hit/N,2))

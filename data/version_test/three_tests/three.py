import sys,os,random; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from common3 import *
import math
D=dates()
def loc(r):
    c=r.get('complex') or {}; s=r.get('street_level') or {}
    return c['factor'] if c.get('applied') else (s.get('factor') or 1.0)
def comps(r,day):
    i=r['inputs']; b='new' if r.get('building_from_complex') not in (None,'None') else i['building']; out=[]; l=abs(loc(r)-1)
    for c in r['comparable_list']:
        if c['outlier']: continue
        ask=c['ask_usd_m2']; ren=(E.RENOVATION_USD_M2[i['condition']]-E.RENOVATION_USD_M2[c['condition']])/ask
        size=(i['area']/c['area'])**E.SIZE_EXPONENT.get(b,0)-1
        rest=c['adjusted_usd_m2']/(ask*(1+ren)*(1+size))-1 if 1+ren>0 else 0
        parts=[abs(ren),abs(size),abs(rest),l]
        age=max(0,(day-dt.datetime.fromisoformat(D[int(c['id'])])).days) if int(c['id']) in D else 0
        out.append(dict(adj=c['adjusted_usd_m2'],gross=sum(parts)+.05,big=max(parts),ren=abs(ren),age=age))
    return out
def wmed(v,w):
    z=sorted(zip(v,w)); t=sum(w); a=0
    for k,(x,y) in enumerate(z):
        if a+y>=t/2-1e-12:
            if abs(a+y-t/2)<1e-9 and k+1<len(z): return (x+z[k+1][0])/2
            return x
        a+=y
def wmean(v,w): return sum(a*b for a,b in zip(v,w))/sum(w)
med=lambda C:st.median(c['adj'] for c in C)
def limit(lo,hi,single,need):
    def f(C):
        for t in (lo,hi):
            k=[c for c in C if c['gross']<=t and c['big']<=single]
            if len(k)>=need: return med(k)
        return med(C)
    return f
def close(h,stat=wmed): return lambda C: stat([c['adj'] for c in C],[math.exp(-c['gross']/h) for c in C])
def nearest(n,stat): 
    def f(C):
        k=sorted(C,key=lambda c:c['gross'])[:n]; return stat([c['adj'] for c in k],[1/(.05+c['gross']) for c in k])
    return f
def fresh(t): return lambda C: wmed([c['adj'] for c in C],[.5**(c['age']/t) for c in C])
def newer(d,need=3):
    def f(C):
        k=[c for c in C if c['age']<=d]; return med(k if len(k)>=need else C)
    return f
V={'today: median of all':med,
 'T1 bank limit 25/35%, each<=15%, 3+':limit(.25,.35,.15,3),
 'T1 same, 8+ comparables':limit(.25,.35,.15,8),
 'T1 total only 25/35%, 3+':limit(.25,.35,9,3),
 'T1 total only 35/50%, 8+':limit(.35,.50,9,8),
 'T2 closer counts more, mild':close(.30),'T2 closer counts more, medium':close(.15),'T2 closer counts more, strong':close(.07),
 'T2 weighted average, medium':close(.15,wmean),
 'T2 only 5 closest, weighted avg':nearest(5,wmean),'T2 only 10 closest, weighted avg':nearest(10,wmean),
 'T3 half weight per 14 days':fresh(14),'T3 half weight per 7 days':fresh(7),'T3 half weight per 2 days':fresh(2),
 'T3 only ads of last 21 days':newer(21),'T3 only ads of last 3 days':newer(3,8)}
def errs(R,f,day):
    o=[]
    for r in R:
        C=comps(r,day); p=.75 if isinstance(r.get('appraiser'),dict) else 1.0
        o.append(((1+r['error_pct']/100)*(f(C)/med(C))**p-1)*100)
    return o
def line(e): a=[abs(x) for x in e]; n=len(a); return [round(100*sum(x<=t+1e-6 for x in a)/n) for t in (5,10,20)]+[round(st.median(a),1),round(st.mean(a),2)]
if __name__=='__main__':
    R=now(); day=dt.datetime(2026,12,13); base=errs(R,med,day)
    print('5%,10%,20%,median,mean | change in mean miss, 95% range, better/worse flats (by >1 point)')
    for n,f in V.items():
        e=errs(R,f,day); d=[abs(a)-abs(b) for a,b in zip(e,base)]; rnd=random.Random(1)
        b=sorted(st.mean(rnd.choices(d,k=len(d))) for _ in range(3000))
        print(f'{n:38s}',line(e),f'{st.mean(d):+.2f} [{b[75]:+.2f},{b[2925]:+.2f}]',sum(x<-1 for x in d),'/',sum(x>1 for x in d))

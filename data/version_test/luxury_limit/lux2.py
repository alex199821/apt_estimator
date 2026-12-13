import io,contextlib,sys,os
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0,'/Users/macbook/Desktop/apartment-estimator/src')
src=open(__file__.replace('lux2','lux')).read()
from apartment_estimator import complexes as CX0
CX0.COMPLEX_WEIGHT=1.0     # asks, not bank values: the complex's whole premium counts
with contextlib.redirect_stdout(io.StringIO()) as o: exec(src.split("import pickle;")[0])
print('whole premium counted:'); print(o.getvalue().split('---')[-1])
g=collections.defaultdict(list)                 # one vote per complex
for r in res:
    if r[0] in('premium','business'): g[r[4]].append(r)
for j,l in((1,'both increases'),(2,'complex alone ')):
    m=[st.median((r[j]/r[3]-1)*100 for r in z) for z in g.values()]; print(l,'per complex: lean',round(st.median(m),1),'mean miss',round(st.mean(abs(v) for v in m),1),'of',len(m))
r=next(r for r in R if r['key']=='apt_063'); p=.75
for t,k in(('without the class increase',1/1.036),('all increases limited to 1.25',1.25/1.49),('all limited to 1.35',1.35/1.49)): print('apt_063',t,'%+.1f -> %+.1f'%(r['error_pct'],((1+r['error_pct']/100)*k**p-1)*100))

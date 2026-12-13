"""Which pricing rules rest on only a few flats? (the user, 13 Dec 2026). The 112 only. For each rule: how many flats it moves, and the
score of the 112 with the rule switched off. Factors that multiply the whole quote are divided out of the saved result; the AI appraiser
works on the same adjusted prices, so it moves with them (except street and complex, which reach only the median's 75%)."""
import sys,json,statistics as st
from pathlib import Path
ROOT=Path(__file__).resolve().parents[3]; sys.path[:0]=[str(ROOT/'src'),str(ROOT/'data/version_test/three_tests')]
from common3 import now,E
R=now(); assert len(R)==112
U={b['blind_key']:b['url'] for b in json.load(open(ROOT/'data/bank_valuations.json'))['apartments']}
F=set(E.Subject.__dataclass_fields__)
def subj(r): return E.Subject(**{k:v for k,v in r['inputs'].items() if k in F and k not in('street_id','complex_name')})
def med_with(r,gap):   # the median if the flat's renovation level were priced at gap $/m2
    v=[]; own=E.RENOVATION_USD_M2[r['inputs']['condition']]
    for c in r['comparable_list']:
        if c['outlier']: continue
        g=E.RENOVATION_USD_M2[c['condition']]; v.append(c['adjusted_usd_m2']*(c['ask_usd_m2']-g+gap)/(c['ask_usd_m2']-g+own))
    return st.median(v)
def level(name,gap): return lambda r,s: med_with(r,E.RENOVATION_USD_M2[name])/med_with(r,gap) if r['inputs']['condition']==name else 1.
def ff(kinds): return lambda r,s: (E.kind_factor(s.first_floor,s.building)/E.MARKET_FIRST_FLOOR if s.floor==1 and not s.half_basement and not s.attic and s.first_floor in kinds and E.kind_factor(s.first_floor,s.building)==E.subject_floor_factor(s) else 1.)
def soviet(r,s):
    if s.floor!=1 or s.half_basement or s.building!='old' or (s.total_floors or 0)<5: return 1.
    k=E.kind_factor(s.first_floor,s.building) or E.MARKET_FIRST_FLOOR; return min(k,E.SOVIET_FIRST_FLOOR)/k
top=lambda s: s.floor==s.total_floors and s.floor!=1 and not s.attic and not E.is_luxury_top(s)
p75=lambda r: .75 if isinstance(r.get('appraiser'),dict) else 1.
RULES={ # name: (factor now in the quote, where the number comes from)
 'Luxury top floor (own floor or lift) priced as premium':(lambda r,s: E.CLASS_FACTOR['premium']/E.CLASS_FACTOR.get(s.building_class,1)/.97 if E.is_luxury_top(s) else 1.,"user's rule, not measured"),
 'Extension on a Soviet block x0.92':(lambda r,s:E.extension_factor(s),'106 ads'),
 'Duplex in a Soviet block x0.92':(lambda r,s:E.duplex_factor(s),'67 ads (-17 to -1%)'),
 'Big terrace counts less':(lambda r,s:E.terrace_factor(s),'95 ads over 30%'),
 'Complex premium (x0.75 of its gap)':(lambda r,s:(r['complex']['factor']/((r.get('street_level') or {}).get('factor') or 1))**p75(r) if (r.get('complex') or {}).get('applied') else 1.,'0.75 fitted on 13 test flats'),
 'Premium building x1.15':(lambda r,s:1.15 if s.building=='new' and s.building_class=='premium' and not E.is_luxury_top(s) else 1.,'13 ads, capped'),
 'Run-down yard first floor x0.81':(ff({'run_down_yard'}),'31 ads'),
 'Low-quality first floor x0.89/0.76':(ff({'low_quality'}),'93 and 24 ads'),
 'Dark first floor x0.91/0.77':(ff({'dark'}),'172 and 54 ads'),
 'Bright/normal first floor':(ff({'bright','normal','own_garden'}),'17 to 93 ads'),
 'Soviet first floor at most x0.90':(soviet,'market says -5.5%; -10% chosen on the test flats'),
 'Half-basement x0.82':(lambda r,s:E.HALF_BASEMENT_FACTOR if s.half_basement else 1.,'61 and 9 ads'),
 'Attic x0.85':(lambda r,s:E.ATTIC_FACTOR if s.attic else 1.,'51 ads'),
 'No balcony x0.95':(lambda r,s:E.no_balcony_factor(s),'16 ads (-16 to +4%)'),
 'Poor-quality new building, halfway to Soviet':(lambda r,s:float(r['poor_build']) if r.get('poor_build') not in(None,'None') else 1.,'made for one flat'),
 'Level "premium" +$150':(level('premium',0),'first guess'),
 'Level "needs full renovation" -$350':(level('needs_full_renovation',-200),'first guess'),
 'Level "in progress" -$300':(level('in_progress',-400),'first guess'),
 'Level "standard" -$100':(level('standard',0),'first guess'),
 'Top floor x0.97':(lambda r,s:.97 if top(s) else 1.,'all ads'),
 'Top floor without a lift x0.95 more':(lambda r,s:.95 if top(s) and s.no_elevator else 1.,'not measured'),
 'Economy building x0.93':(lambda r,s:.93 if s.building=='new' and s.building_class=='economy' else 1.,'73 ads'),
 'Business building x1.036':(lambda r,s:1.036 if s.building=='new' and s.building_class=='business' and not E.is_luxury_top(s) else 1.,'92 ads'),
 'Built 2013-2019 x1.03':(lambda r,s:E.SUBJECT_ERA_FACTOR.get(s.building_era,1.) if s.building=='new' else 1.,'193 ads (0 to +5%)'),
 'Street level, half of its gap':(lambda r,s:((r.get('street_level') or {}).get('factor') or 1)**p75(r) if not (r.get('complex') or {}).get('applied') else 1.,'all ads; the half fitted on test flats'),
 'AI appraiser, 25%':(lambda r,s:r['appraiser']['factor'] if isinstance(r.get('appraiser'),dict) else 1.,'25% fitted on test flats'),
}
S={r['key']:subj(r) for r in R}; FX={n:{r['key']:f(r,S[r['key']]) for r in R} for n,(f,_) in RULES.items()}
def err(off): 
    o={}
    for r in R:
        k=1.
        for n in off: k*=FX[n][r['key']]
        o[r['key']]=((1+r['error_pct']/100)/k-1)*100
    return o
def line(e): a=[abs(x) for x in e.values()]; n=len(a); c=lambda t:sum(x<=t+1e-6 for x in a); return f"{c(5):3d} {c(10):3d} {c(20):3d}  median {st.median(a):.1f} mean {st.mean(a):.2f}"
if __name__=='__main__':
    base=err([]); print(f"{'TODAY':50s}        {line(base)}"); out=[]
    for n,(f,src) in RULES.items():
        t=[k for k,v in FX[n].items() if abs(v-1)>.004]; e=err([n]); d=sum(abs(e[k])-abs(base[k]) for k in t)/112
        h=sum(abs(base[k])<abs(e[k])-.5 for k in t); w=sum(abs(base[k])>abs(e[k])+.5 for k in t); out.append((len(t),n,e,t,src,h,w))
    for m,n,e,t,src,h,w in sorted(out,key=lambda x:x[0]):
        print(f"{n:50s} {m:3d} flats  off: {line(e)} | helps {h} hurts {w} | {src}"+(' | '+', '.join(f"{k} {e[k]:+.0f}->{base[k]:+.0f}" for k in t) if m<=8 else ''))
    few=[n for m,n,*_ in out if m<=8]; mine=sorted({k for m,n,e,t,*_ in out if m<=8 for k in t}); e=err(few)
    print('\nALL rules of 8 flats or fewer off:',len(few),'rules,',len(mine),'flats |',line(e)); print('  those flats: mean miss with the rules',round(st.mean(abs(base[k]) for k in mine),1),'without',round(st.mean(abs(e[k]) for k in mine),1),'| the other flats',round(st.mean(abs(v) for k,v in base.items() if k not in mine),1))
    big=[n for m,n,*_ in out if m>8]; print('the broad rules off instead:',line(err(big)))

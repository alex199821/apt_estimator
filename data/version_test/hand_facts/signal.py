"""Do the typed answers on the 112 explain our misses better than chance? No AI appraiser."""
import json,math,random,statistics as st,sys
D=json.load(open(f'data/version_test/hand_facts/{sys.argv[1]}.json')); A=json.load(open('data/hand_facts_112.json'))
L=lambda e:math.log(1+e/100); X=lambda x:(math.exp(x)-1)*100
rnd=random.Random(5); ours={d['key']:d['plain']['ours']['error'] for d in D}
print('each flat: ours -> yours'); 
for d in sorted(D,key=lambda d:-abs(d['plain']['ours']['error'])):
    o=d['plain']['ours']['error']; print(' ',d['key'],f"{o:+6.1f} -> {d['plain']['yours']['error']:+6.1f}",{n:round(v['error']-o,1) for n,v in d['one_at_a_time'].items() if v and abs(v['error']-o)>.05})
def s(e): a=[abs(x) for x in e]; n=len(a); return f"n={n} mean {st.mean(a):.1f} med {st.median(a):.1f} 5/10/20: {sum(x<=5.0001 for x in a)}/{sum(x<=10.0001 for x in a)}/{sum(x<=20.0001 for x in a)}"
print('ours',s(ours.values())); print('yours',s(d['plain']['yours']['error'] for d in D))
for n in ('condition','quality','age','balcony','first_floor','lift'):
    mv=[L(d['one_at_a_time'][n]['error'])-L(ours[d['key']]) if d['one_at_a_time'].get(n) else 0 for d in D]
    if not any(abs(m)>1e-6 for m in mv): continue
    val=lambda m: st.mean(abs(X(L(ours[d['key']])+x)) for d,x in zip(D,m))
    luck=0
    for _ in range(20000):
        m=mv[:]; rnd.shuffle(m); luck+=val(m)<=val(mv)+1e-9
    print(f"{n:12s} all 21: {st.mean(abs(v) for v in ours.values()):.2f} -> {val(mv):.2f} | same average cut on all: {val([st.mean(mv)]*len(D)):.2f} | by chance {luck/200:.1f}%")
print('\nrating against signed miss (higher = we price too high)')
for f in ('spot','light','view','layout'):
    g={v:[ours[k] for k in ours if A[k].get(f)==v] for v in ('worse','usual','better')}
    pts=[({'worse':-1,'usual':0,'better':1}[A[k][f]],ours[k]) for k in ours if A[k].get(f) in('worse','usual','better')]
    r=st.correlation(*zip(*pts)); y=[b for _,b in pts]; luck=0
    for _ in range(10000): rnd.shuffle(y); luck+=abs(st.correlation([a for a,_ in pts],y))>=abs(r)-1e-9
    print(f"{f:7s}",{v:(len(e),round(st.mean(e),1)) if e else 0 for v,e in g.items()},f'correlation {r:+.2f}, by chance {luck/100:.0f}%')
order=['ruined','needs_full_renovation','old_livable','standard','modern','premium']
low=[ours[d['key']] for d in D if 'condition' in d['changes'] and 'condition' in d['changes']['condition'] and d['key']!='apt_056']; same=[ours[d['key']] for d in D if not('condition' in d['changes'] and 'condition' in d['changes']['condition'])]
print('you rated renovation lower than our photos:',len(low),'mean signed miss',round(st.mean(low),1),'| same:',len(same),round(st.mean(same),1))
diff=st.mean(low)-st.mean(same); al=low+same; luck=0
for _ in range(20000): rnd.shuffle(al); luck+=st.mean(al[:len(low)])-st.mean(al[len(low):])>=diff
print('difference',round(diff,1),'by chance',luck/200,'%')

import json,gzip,glob,sys,datetime as dt,statistics as st,pickle,os
ROOT='/Users/macbook/Desktop/apartment-estimator/'; S=os.path.dirname(os.path.abspath(__file__))+'/'
sys.path.insert(0,ROOT+'src')
from apartment_estimator import estimate as E
def load(p): return [json.loads(l) for l in open(ROOT+'data/blind_results/'+p+'.jsonl')]
def now():
    m={r['key']:r for r in load('2026-12-13_0215')}
    for p in ('0242','0250','0251','0345'):
        for r in load('2026-12-13_'+p): m[r['key']]=r
    assert not any(int(k.split('_')[1])>120 for k in m)     # never the set-aside flats
    return [r for r in m.values() if r.get('error_pct') is not None]
def dates():
    f=S+'dates.pkl'
    if os.path.exists(f): return pickle.load(open(f,'rb'))
    D={int(x['id']):x['last_updated'] for x in json.load(gzip.open(ROOT+'data/market_full.json.gz'))['listings'] if x.get('last_updated')}
    def walk(o):
        if isinstance(o,dict):
            if 'last_updated' in o and 'id' in o and o['last_updated']:
                try:
                    i=int(o['id']); D[i]=max(D.get(i,''),o['last_updated'])
                except (ValueError,TypeError): pass
            for v in o.values(): walk(v)
        elif isinstance(o,list):
            for v in o: walk(v)
    for q in glob.glob(ROOT+'data/myhome_cache/**/*.json',recursive=True):
        try: walk(json.load(open(q)))
        except Exception: pass
    pickle.dump(D,open(f,'wb')); return D

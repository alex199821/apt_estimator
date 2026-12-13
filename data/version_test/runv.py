"""Price flats with one rebuilt older version of the program: runv.py <version folder> [keys]; no keys = the holdout."""
import json, os, sys, threading, time
from concurrent.futures import ThreadPoolExecutor

R = sys.argv[1].rstrip("/")
keys = sys.argv[2:]
name = os.path.basename(R)
S = "/private/tmp/claude-501/s/725481541150/scratchpad"
os.environ["LANGSMITH_TRACING"] = os.environ["LANGCHAIN_TRACING_V2"] = "false"
os.chdir(R)
sys.path[:0] = [R + "/src", R + "/scripts"]
from dotenv import load_dotenv
load_dotenv("/Users/macbook/Desktop/apartment-estimator/.env")

blind = json.load(open(R + "/data/apartments_blind.json"))["apartments"]
ans = {e["blind_key"]: e for e in json.load(open(R + "/data/bank_valuations.json"))["apartments"]}
todo = [a for a in blind if (a["key"] in keys if keys else ans[a["key"]].get("holdout"))]
if not keys:  # every version reads the holdout flats' photos itself: their saved readings leave this version's own copy
    held = {a["key"] for a in todo}
    for f in os.listdir(R + "/data"):
        if "subjects" in f and f.endswith(".json") and "grades" not in f:
            d = json.load(open(f"{R}/data/{f}"))
            if isinstance(d, dict):
                json.dump({k: x for k, x in d.items() if k not in held}, open(f"{R}/data/{f}", "w"), ensure_ascii=False)

import blind_test as T
import apartment_estimator.estimate as E
import apartment_estimator.photos as P
from apartment_estimator.model import get_model
os.environ["LANGSMITH_TRACING"] = os.environ["LANGCHAIN_TRACING_V2"] = "false"
real = os.path.realpath(R)
for p in (E.__file__, T.__file__, P.__file__, str(T.DATA)):
    assert os.path.realpath(p).startswith(real), p

out = f"{S}/versions_out/{name}{'_check' if keys else ''}.jsonl"
os.makedirs(os.path.dirname(out), exist_ok=True)
open(out, "w").close()
model, lock, t0 = get_model(timeout=60), threading.Lock(), time.time()


def one(a):
    for _ in range(2):
        try:
            o = T.run_one(a, ans[a["key"]], model)
            break
        except Exception as e:
            o = {"key": a["key"], "failed": f"{type(e).__name__}: {e}"[:300]}
    with lock, open(out, "a") as f:
        f.write(json.dumps(o, ensure_ascii=False, default=str) + "\n")


with ThreadPoolExecutor(12) as pool:
    list(pool.map(one, todo))
rows = [json.loads(l) for l in open(out)]
print(name, len(rows), "failed", [(x["key"], x.get("failed")) for x in rows if x.get("error_pct") is None],
      round(time.time() - t0), "s", flush=True)
if keys:
    print("    now: ", sorted((x["key"], x.get("error_pct"), x.get("estimate")) for x in rows))

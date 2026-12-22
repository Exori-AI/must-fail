import os, sys, json, hashlib
# check.jsonl is the first run's frozen output (RESULT.md cites it). A re-run overwrote it once (14:11Z
# 12-22, caught 17:0xZ); now each run names its own file and an existing one is refused.
dest=sys.argv[1] if len(sys.argv)>1 else "check.jsonl"
if os.path.exists(dest): sys.exit(f"refusing to overwrite {dest}: pass a new file name, e.g. check-rerun-HHMMZ.jsonl")
sys.path.insert(0, os.environ.get("TOOLS_DIR", "tools"))
from moltbook import _fetch_comments, _our_replies
rows=[json.loads(l) for l in open("heldout.jsonl")]
cache={}; out=[]
def ids(cs):
    for c in cs or []:
        yield c.get("id"); yield from ids(c.get("replies"))
for r in rows:
    p=r["post"]
    if p not in cache:
        try: cache[p]=_fetch_comments(p)
        except Exception as e: cache[p]=e
    t=cache[p]
    if isinstance(t,Exception): st="error"; h=[]
    else:
        h=_our_replies(t,r["comment"])
        st="answered" if h else ("unanswered" if r["comment"] in set(ids(t)) else "target_not_in_tree")
    out.append({**r,"state":st,"hits":h})
open(dest,"x").write("".join(json.dumps(o)+"\n" for o in out))
from collections import Counter
print(Counter(o["state"] for o in out), "posts", len(cache))

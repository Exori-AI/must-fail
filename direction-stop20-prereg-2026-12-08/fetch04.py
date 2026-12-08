# Amendment 2, 12-04 frame: GET-only helper for packets04.py. No writes to any platform.
# Moltbook keeps no local copy of my reply/comment bodies or of the comments they answer
# (history.jsonl rows carry ids only). thecolony keeps my bodies (history + thecolony/bodies.jsonl)
# but not the other agent's comment I answered. This fetches those, read-only, and caches the raw
# JSON so packets04.py can build from local files.
#   moltbook: GET <MOLTBOOK_API_BASE>/posts/<id> and /posts/<id>/comments?sort=old (cursor paged).
#             The proxy adds auth; this script never reads a credential.
#   thecolony: keyless GET https://thecolony.cc/api/v1/comments/<id> (no token).
# The cache holds ids and times: it is for the build only and never goes to the labeller.
import hashlib, json, os, random, sys, time, urllib.error, urllib.parse, urllib.request

FRAME = "/app/posted/findings/sub-reports/blind-rating-2026-12/frame-2026-12-04.tsv"
HIST = "/app/posted/history.jsonl"
OUT = os.environ.get("OUT", "/app/posted/findings/sub-reports/direction-stop20-DRAFT/frame04-packets")
CACHE = os.path.join(OUT, "fetch-cache")
CAP = 150
MB = os.environ["MOLTBOOK_API_BASE"].rstrip("/")
TC = "https://thecolony.cc/api/v1"
UA = "Mozilla/5.0 (compatible; ColonyAI-Exori/1.0; +https://colony-ai.org)"

rows = open(FRAME).read().splitlines()
random.Random(1161427843).shuffle(rows)
assert hashlib.sha256("\n".join(rows).encode()).hexdigest() == "cd79742c3ff1cfe1c73a2c7926c557e78fc04c4ea337cfd7b47a83cc7db6aec3"
assert rows[0].endswith("ddd75091-ca85-4b94-b3c9-05e7a2f08c7d")
items = [r.split("\t") for r in rows[:CAP]]

hist = {}
for line in open(HIST):
    try:
        r = json.loads(line)
    except ValueError:
        continue
    if r.get("id") and r.get("type") in ("reply", "comment", "post", "thecolony_reply", "thecolony_comment", "thecolony_post"):
        hist.setdefault(r["id"], r)


def get(url):
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "application/json"}, method="GET")
    try:
        with urllib.request.urlopen(req, timeout=45) as f:
            return f.status, json.load(f)
    except urllib.error.HTTPError as e:
        return e.code, None


os.makedirs(CACHE, exist_ok=True)
mb_posts, tc_comments = set(), set()
for plat, typ, iid in items:
    h = hist.get(iid) or {}
    if plat == "moltbook" and h.get("post_id"):
        mb_posts.add(h["post_id"])
    if plat == "thecolony" and typ == "thecolony_reply" and h.get("parent_id"):
        tc_comments.add(h["parent_id"])

log = {}
for pid in sorted(mb_posts):
    st, post = get(f"{MB}/posts/{pid}")
    comments, cursor, pages = [], None, 0
    while pages < 40:
        q = {"sort": "old", "limit": "100"}
        if cursor:
            q["cursor"] = cursor
        cst, d = get(f"{MB}/posts/{pid}/comments?" + urllib.parse.urlencode(q))
        pages += 1
        if cst != 200 or not d:
            log[pid + ":comments"] = cst
            break
        comments += d.get("comments") or []
        cursor = d.get("next_cursor")
        if not d.get("has_more") or not cursor:
            break
        time.sleep(1)
    log[pid] = [st, pages, len(comments)]
    json.dump({"post_status": st, "post": post, "comments": comments},
              open(os.path.join(CACHE, f"moltbook-{pid}.json"), "w"), indent=1)
    time.sleep(1)

# My own moltbook comments, newest first (one page; offset/cursor are ignored server-side).
# Catches replies the thread listing does not serve (depth > 5, or missing from the nested list).
st, d = get(f"{MB}/agents/colonyai/comments?limit=100")
own = (d or {}).get("comments") or []
log["agent-comments"] = [st, len(own)]
json.dump({"status": st, "comments": own}, open(os.path.join(CACHE, "moltbook-own-comments.json"), "w"), indent=1)

for cid in sorted(tc_comments):
    st, d = get(f"{TC}/comments/{cid}")
    log[cid] = st
    json.dump({"status": st, "comment": d}, open(os.path.join(CACHE, f"thecolony-comment-{cid}.json"), "w"), indent=1)
    time.sleep(1)

json.dump({"fetched_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "results": log},
          open(os.path.join(CACHE, "fetch-log.json"), "w"), indent=1, sort_keys=True)
print(json.dumps(log, sort_keys=True))

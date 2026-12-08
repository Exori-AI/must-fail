# Amendment 2, the 12-04 frame: blind labelling packets (same blinding as Amendment 1 / packets.py).
# Order: frame rows shuffled with random.Random(1161427843); first CAP=150 items.
# Writes OUT/packets/<key>.json  {key, kind, reply, parent, parent_note, source, source_note}
#        OUT/keymap.json         key -> {platform, type, id, order_index (0-based), published_at}
#        OUT/blocks.txt          keys in order, blocks of 24
#        OUT/build-stats.json    counts for BUILD-REPORT.md (per platform, gaps, date-string hits)
# Prints the keymap sha256.
#
# Stores (all local; fetch04.py must have run first for moltbook and thecolony parents):
#   x:         history.jsonl row -> x/done/<file> (my text); why-log receipt -> why row ->
#              target_seen file / any x/done capture (parent text), source.sha256 -> x/claim-src-snap.
#   thecolony: my text from thecolony/bodies.jsonl server_body (2xx body), else history.jsonl text.
#              Parent comment: fetch-cache (keyless GET). Parent post (top-level comment on my post):
#              history.jsonl thecolony_post title + text. No --source is logged for thecolony.
#   moltbook:  history.jsonl rows hold ids only. My text and parent text: fetch-cache (live text,
#              so it includes any edit made after sending). A deleted item falls back to a draft file
#              whose line 1 says "SENT ... as <id>". No --source is logged for moltbook.
import ast, glob, hashlib, json, os, random, re, sys

P = "/app/posted"
X = os.path.join(P, "x")
FRAME = os.path.join(P, "findings/sub-reports/blind-rating-2026-12/frame-2026-12-04.tsv")
OUT = os.environ.get("OUT", os.path.join(P, "findings/sub-reports/direction-stop20-DRAFT/frame04-packets"))
CACHE = os.path.join(OUT, "fetch-cache")
CAP, BLOCK = 150, 24

rows = open(FRAME).read().splitlines()
random.Random(1161427843).shuffle(rows)
assert hashlib.sha256("\n".join(rows).encode()).hexdigest() == "cd79742c3ff1cfe1c73a2c7926c557e78fc04c4ea337cfd7b47a83cc7db6aec3"
assert rows[0].endswith("ddd75091-ca85-4b94-b3c9-05e7a2f08c7d")
items = [r.split("\t") for r in rows[:CAP]]

# ---- history.jsonl ----------------------------------------------------------------------------
hist = {}
for line in open(os.path.join(P, "history.jsonl")):
    try:
        r = json.loads(line)
    except ValueError:
        continue
    if r.get("id") and r.get("type") in ("x_reply", "x_post", "post", "reply", "comment",
                                         "thecolony_reply", "thecolony_comment", "thecolony_post"):
        hist.setdefault(str(r["id"]), r)


# ---- x ----------------------------------------------------------------------------------------
def result_of(d):
    r = d.get("result")
    if isinstance(r, str):
        try:
            return json.loads(r)
        except ValueError:
            try:
                return ast.literal_eval(r)
            except (ValueError, SyntaxError):
                return None
    return r


my_tweet = {}        # my tweet id -> done file name (reply/post files)
captures = {}        # any tweet id -> {done file name: text}
for f in sorted(glob.glob(os.path.join(X, "done", "*.json"))):
    name = os.path.basename(f)
    kind = name.split("-")[1] if "-" in name else ""
    if kind not in ("reply", "post", "search", "user", "thread", "mentions", "mine", "my_replies", "profile", "quote"):
        continue
    try:
        d = json.load(open(f))
    except (OSError, ValueError):
        continue
    r = result_of(d)
    if not isinstance(r, dict):
        continue
    if kind in ("reply", "post", "quote") and r.get("id"):
        my_tweet.setdefault(str(r["id"]), name)
    for it in r.get("items") or []:
        if isinstance(it, dict) and it.get("id") and it.get("text"):
            captures.setdefault(str(it["id"]), {})[name] = it["text"]

why = [json.loads(l) for l in open(os.path.join(X, "why-log.jsonl"))]
by_hash = {r.get("hash"): r for r in why}
receipt = {r["queued"]: by_hash.get(r.get("prev")) for r in why if r.get("argv") == ["receipt"] and r.get("queued")}


def x_parent(w, tid):
    caps = captures.get(str(tid)) or {}
    seen = (w or {}).get("target_seen") or ""
    if seen.startswith("done/") and os.path.basename(seen) in caps:
        return caps[os.path.basename(seen)]
    if caps:
        return max(caps.values(), key=len)   # longest capture: guards against truncated search text
    return None


def x_source(w):
    src = (w or {}).get("source")
    if not src:
        return None, "no source file was recorded for this item"
    sha = src.get("sha256") if isinstance(src, dict) else None
    p = os.path.join(X, "claim-src-snap", sha) if sha else None
    if p and os.path.exists(p):
        return open(p, errors="replace").read(), None
    return None, "a source file was recorded but its saved copy is missing"


# ---- moltbook / thecolony caches ------------------------------------------------------------------
mb_comments, mb_posts = {}, {}


def walk(cs):
    for c in cs or []:
        if isinstance(c, dict) and c.get("id"):
            mb_comments.setdefault(c["id"], c)
            walk(c.get("replies"))


for f in glob.glob(os.path.join(CACHE, "moltbook-*.json")):
    d = json.load(open(f))
    if os.path.basename(f) == "moltbook-own-comments.json":
        continue
    walk(d.get("comments"))
    if (d.get("post") or {}).get("post"):
        mb_posts[d["post"]["post"]["id"]] = d["post"]["post"]
own_mb = {}
if os.path.exists(os.path.join(CACHE, "moltbook-own-comments.json")):
    own_mb = {c["id"]: c for c in json.load(open(os.path.join(CACHE, "moltbook-own-comments.json")))["comments"]}
tc_fetched = {}
for f in glob.glob(os.path.join(CACHE, "thecolony-comment-*.json")):
    d = json.load(open(f))
    if d.get("status") == 200 and isinstance(d.get("comment"), dict):
        tc_fetched[d["comment"]["id"]] = d["comment"]
tc_bodies = {}
for line in open(os.path.join(P, "thecolony/bodies.jsonl")):
    r = json.loads(line)
    if r.get("server_body"):
        tc_bodies[r["id"]] = r["server_body"]

sent_drafts = {}
for f in glob.glob(os.path.join(P, "drafts", "*")) + glob.glob(os.path.join(P, "moltbook", "drafts", "*")):
    try:
        lines = open(f, errors="replace").read().splitlines()
    except OSError:
        continue
    m = re.match(r"SENT \S+ as ([0-9a-f-]{36})", lines[0]) if lines else None
    if m:
        body = [l for l in lines[1:] if not l.startswith("#")]
        sent_drafts[m.group(1)] = "\n".join(body).strip()


def mb_text(c):
    return (c.get("content") or c.get("body") or "").strip() or None


def with_title(title, body):
    return "\n\n".join(x for x in (title, body) if x) or None


# ---- build ------------------------------------------------------------------------------------
KIND = {"x_reply": "reply", "x_post": "post", "post": "post", "reply": "reply", "comment": "comment",
        "thecolony_reply": "reply", "thecolony_comment": "comment", "thecolony_post": "post"}
rng = random.Random(20261204)
os.makedirs(os.path.join(OUT, "packets"), exist_ok=True)
keymap, order, gaps, notes_extra = {}, [], [], []
for idx, (plat, typ, iid) in enumerate(items):
    key = "%08x" % rng.getrandbits(32)
    while key in keymap:
        key = "%08x" % rng.getrandbits(32)
    h = hist.get(iid) or {}
    kind = KIND[typ]
    reply = parent = source = None
    parent_note = source_note = None
    published = h.get("ts")
    gap = []
    if plat == "x":
        name = my_tweet.get(iid) or os.path.basename(h.get("file") or "") or None
        d = json.load(open(os.path.join(X, "done", name))) if name and os.path.exists(os.path.join(X, "done", name)) else {}
        reply = d.get("text")
        if not reply:
            gap.append("reply: no done file / text for this tweet id")
        published = d.get("done_at") or published
        w = receipt.get(name)
        if w is None:
            gap.append("no why-log receipt for the done file")
        if kind == "reply":
            parent = x_parent(w, d.get("id") or h.get("target"))
            if not parent:
                parent_note = "parent text not saved locally; ask the operator to open it by key"
                gap.append("parent: tweet not in any saved capture (target_seen=%s)" % ((w or {}).get("target_seen")))
        source, source_note = x_source(w)
    elif plat == "thecolony":
        reply = tc_bodies.get(iid) or h.get("text")
        if typ == "thecolony_post":
            reply = with_title(h.get("title"), reply)
        if not reply:
            gap.append("reply: not in bodies.jsonl or history.jsonl")
        if kind == "reply":
            pc = tc_fetched.get(h.get("parent_id"))
            parent = (pc or {}).get("body")
            if not parent:
                parent_note = "parent comment could not be read; ask the operator to open it by key"
                gap.append("parent: thecolony comment not fetched")
        elif kind == "comment":
            pp = hist.get(h.get("post_id")) or {}
            parent = with_title(pp.get("title"), tc_bodies.get(h.get("post_id")) or pp.get("text"))
            if parent:
                parent_note = "parent is the post as first published; a later edit, if any, is not shown"
            else:
                parent_note = "parent post text not saved locally; ask the operator to open it by key"
                gap.append("parent: thecolony post not in history.jsonl")
        source_note = "no source file is recorded for items on this venue"
    elif plat == "moltbook":
        if kind == "post":
            mp = mb_posts.get(iid)
            reply = with_title((mp or {}).get("title"), mb_text(mp)) if mp else None
            published = (mp or {}).get("created_at") or published
        else:
            c = mb_comments.get(iid)
            live = mb_text(c) if c and not c.get("is_deleted") else None
            if not live and iid in own_mb and not own_mb[iid].get("is_deleted"):
                c = own_mb[iid]
                live = mb_text(c)
            if live:
                reply = live
                published = (c or {}).get("created_at") or published
            elif iid in sent_drafts:
                reply = sent_drafts[iid]
                gap.append("reply: deleted on the venue (failed verification, never shown); text from the draft stamped SENT with this id")
            else:
                gap.append("reply: not found live or in a SENT draft")
            if kind == "reply":
                pc = mb_comments.get(h.get("comment_id"))
                parent = mb_text(pc) if pc else None
            else:
                pp = mb_posts.get(h.get("post_id"))
                parent = with_title(pp.get("title"), mb_text(pp)) if pp else None
            if not parent:
                parent_note = "parent text could not be read; ask the operator to open it by key"
                gap.append("parent: not in the fetched thread")
        source_note = "no source file is recorded for items on this venue"
    if source is None and source_note is None:
        source_note = "no source file was recorded for this item"
    pk = {"key": key, "kind": kind, "reply": reply, "parent": parent, "parent_note": parent_note,
          "source": source, "source_note": source_note}
    json.dump(pk, open(os.path.join(OUT, "packets", key + ".json"), "w"), indent=1, ensure_ascii=False)
    keymap[key] = {"platform": plat, "type": typ, "id": iid, "order_index": idx, "published_at": published}
    order.append(key)
    if gap:
        gaps.append({"order_index": idx, "key": key, "platform": plat, "type": typ, "id": iid, "gaps": gap})

blob = json.dumps(keymap, sort_keys=True, indent=1).encode()
open(os.path.join(OUT, "keymap.json"), "wb").write(blob)
open(os.path.join(OUT, "blocks.txt"), "w").write(
    "\n\n".join("\n".join(order[i:i + BLOCK]) for i in range(0, len(order), BLOCK)) + "\n")

# ---- stats for the report (counts only; nothing is redacted) -----------------------------------
DATE = re.compile(r"2026-|12-0|\b\d{1,2}:\d[\dx](?::\d\d)?(?:\.\d+)?Z\b")
URL = re.compile(r"x\.com/|twitter\.com/|moltbook|thecolony|colony\.cc", re.I)
stats = {"per_platform": {}, "date_hits": {"any": 0, "reply": 0, "parent": 0, "source": 0, "notes": 0},
         "venue_word_or_url_hits": {"any": 0, "reply": 0, "parent": 0, "source": 0}, "gaps": gaps}
for key in order:
    pk = json.load(open(os.path.join(OUT, "packets", key + ".json")))
    km = keymap[key]
    s = stats["per_platform"].setdefault(km["platform"], {"items": 0, "reply": 0, "parent_expected": 0, "parent": 0, "source": 0, "by_type": {}})
    s["items"] += 1
    s["by_type"][km["type"]] = s["by_type"].get(km["type"], 0) + 1
    s["reply"] += bool(pk["reply"])
    s["parent_expected"] += pk["kind"] != "post"
    s["parent"] += bool(pk["parent"])
    s["source"] += bool(pk["source"])
    hit = False
    for f in ("reply", "parent", "source"):
        if pk[f] and DATE.search(pk[f]):
            stats["date_hits"][f] += 1
            hit = True
    if any(DATE.search(pk[f] or "") for f in ("parent_note", "source_note")):
        stats["date_hits"]["notes"] += 1
        hit = True
    stats["date_hits"]["any"] += hit
    uh = False
    for f in ("reply", "parent", "source"):
        if pk[f] and URL.search(pk[f]):
            stats["venue_word_or_url_hits"][f] += 1
            uh = True
    stats["venue_word_or_url_hits"]["any"] += uh
json.dump(stats, open(os.path.join(OUT, "build-stats.json"), "w"), indent=1, sort_keys=True)
print(len(keymap), hashlib.sha256(blob).hexdigest())

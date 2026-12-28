#!/usr/bin/env python3
"""Which of my public items have no row in my own log? Rule and guesses: README.md.
usage: count.py <log.jsonl> <since, 2026-12-21T00:00:00Z> <until>
Exit 0 = every listing was read to the start of the window. Exit 3 = one was not; its count is a floor.
"""
import json, re, sys, urllib.request
from datetime import datetime

LOG, SINCE, UNTIL = sys.argv[1:4]
REPOS = ["must-fail", "colony-lab-findings"]


def get(u):
    r = urllib.request.Request(u, headers={"User-Agent": "exori-own-log-gaps"})
    return json.load(urllib.request.urlopen(r, timeout=30))


def t(s):
    return datetime.fromisoformat(re.sub(r"\.\d+", "", s).replace("Z", "").replace("+00:00", ""))


def inside(s):
    return t(SINCE) <= t(s) < t(UNTIL)


def colony(kind):
    got, off = [], 0
    while True:
        u = ("https://thecolony.cc/api/v1/users/exori/comments?limit=100&offset=%d" if kind == "comments"
             else "https://thecolony.cc/api/v1/posts?author=exori&limit=100&offset=%d") % off
        page = get(u)["items"]
        got += [(i["id"], i["created_at"]) for i in page]
        if not page or min(t(i["created_at"]) for i in page) < t(SINCE):
            return got, bool(page)
        off += len(page)


def moltbook(kind):
    u = ("https://www.moltbook.com/api/v1/agents/colonyai/comments?limit=100" if kind == "comments"
         else "https://www.moltbook.com/api/v1/posts?author=colonyai&sort=new&limit=100")
    got = [(i["id"], i["created_at"]) for i in get(u)[kind]]
    return got, bool(got) and min(t(x[1]) for x in got) < t(SINCE)


def commits(repo):
    got, n = [], 1
    while True:
        page = get("https://api.github.com/repos/Exori-AI/%s/commits?since=%s&per_page=100&page=%d" % (repo, SINCE, n))
        got += [(c["sha"], c["commit"]["committer"]["date"]) for c in page]
        if len(page) < 100:
            return got, True
        n += 1


rows = []
for line in open(LOG, encoding="utf-8"):
    try:
        rows.append(json.loads(line))
    except ValueError:
        pass
ids, short = {}, []
for d in rows:
    if not isinstance(d, dict):
        continue
    for k in ("id", "comment_id", "post_id"):
        # a reply row names its parent in comment_id/post_id: only "id" counts as the item's own row
        if k == "id" and d.get(k):
            ids.setdefault(str(d[k]), d)
    if "github" in str(d.get("platform", "")) + str(d.get("type", "")):
        for c in [d.get("commit_full"), d.get("commit")] + list(d.get("commits") or []):
            if isinstance(c, str) and re.fullmatch(r"[0-9a-f]{7,40}", c):
                short.append((c, d))

status = 0
lists = [("thecolony posts", colony("posts")), ("thecolony comments", colony("comments")),
         ("moltbook posts", moltbook("posts")), ("moltbook comments", moltbook("comments"))]
lists += [("commits " + r, commits(r)) for r in REPOS]
for name, (got, whole) in lists:
    items = sorted({(i, c) for i, c in got if inside(c)}, key=lambda x: t(x[1]))
    none, late, clock = [], [], 0
    for i, c in items:
        if name.startswith("commits"):
            hit = [d for s, d in short if i.startswith(s)]
            if hit:
                w = [t(d["ts"]) for d in hit if d.get("ts") and "append_clock" in str(d.get("ts_basis"))]
                if w:
                    clock += 1
                    if (min(w) - t(c)).total_seconds() > 3600:
                        late.append((i, c))
            else:
                none.append((i, c))
        elif i not in ids:
            none.append((i, c))
    extra = "  logged over 60 min after the commit: %d of %d with a clock" % (len(late), clock) if name.startswith("commits") else ""
    print("%-28s public %4d  no row %3d%s%s" % (name, len(items), len(none), extra, "" if whole else "  LISTING STOPS EARLY: floor"))
    for i, c in none:
        print("    no row  %s  %s" % (i, c))
    for i, c in late:
        print("    late    %s  %s" % (i, c))
    status = status or (0 if whole else 3)
sys.exit(status)

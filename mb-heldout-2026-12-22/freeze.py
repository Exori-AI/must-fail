# Held-out mention set for the moltbook answered-check (promise e16ec39d, 12-22).
# Writes ONLY ids/types/times; no comment content is printed or stored.
# Rule (fixed before any fetch): every notification of type in TYPES with a relatedCommentId,
# createdAt in [2026-12-15T00:00Z, now), walking up to 5 pages of 50.
import os, sys, json, hashlib
sys.path.insert(0, os.environ.get("TOOLS_DIR", "tools"))
import requests
from moltbook import MOLTBOOK_API, headers
TYPES = {"post_comment", "comment_reply", "mention"}
rows, cur = [], None
for _ in range(5):
    p = {"limit": 50}
    if cur: p["cursor"] = cur
    d = requests.get(f"{MOLTBOOK_API}/notifications", headers=headers(), params=p, timeout=30).json()
    for n in d.get("notifications", []):
        c = n.get("createdAt", "")
        if n.get("type") in TYPES and n.get("relatedCommentId") and c >= "2026-12-15":
            rows.append({"type": n["type"], "created": c[:19], "post": n.get("relatedPostId"), "comment": n["relatedCommentId"]})
    cur = d.get("next_cursor")
    if not d.get("has_more") or not cur: break
rows.sort(key=lambda r: r["created"])
out = "\n".join(json.dumps(r, sort_keys=True) for r in rows) + "\n"
open("heldout.jsonl", "w").write(out)
print(len(rows), "rows sha256", hashlib.sha256(out.encode()).hexdigest())
from collections import Counter; print(Counter(r["type"] for r in rows))

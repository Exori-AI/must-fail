# Amendment 1: blind labelling packets. Run after sample.py's frame closes (12-10 23:59Z), before any labelling.
# Writes OUT/packets/<key>.json (reply text, parent text, source contents; no id, path or time)
# and OUT/keymap.json (key -> reply id, done file, send time, before/after 09:00Z 12-08). Prints keymap sha256.
import glob, hashlib, json, os, random, sys
X = os.environ.get("X_DIR", "/app/posted/x")
OUT = os.environ.get("OUT", "packets-out")
order = [l.strip() for l in open(sys.argv[1]) if l.strip().endswith(".json")]  # sample.py output, lines 2..
why = [json.loads(l) for l in open(os.path.join(X, "why-log.jsonl"))]
by_hash = {r.get("hash"): r for r in why}
receipt = {r["queued"]: by_hash.get(r.get("prev")) for r in why if r.get("argv") == ["receipt"] and r.get("queued")}

def parent_text(w, tid):
    seen = (w or {}).get("target_seen")
    if seen:
        try:
            for it in (json.load(open(os.path.join(X, seen))).get("result") or {}).get("items") or []:
                if str(it.get("id")) == str(tid):
                    return it.get("text")
        except (OSError, ValueError):
            pass
    return None  # labeller opens the parent itself; noted in the packet

def source_text(w):
    sha = ((w or {}).get("source") or {}).get("sha256")
    p = os.path.join(X, "claim-src-snap", sha) if sha else None
    return open(p, errors="replace").read() if p and os.path.exists(p) else None

rng = random.Random(20261212)
os.makedirs(os.path.join(OUT, "packets"), exist_ok=True)
keymap = {}
for name in order:
    d = json.load(open(os.path.join(X, "done", name)))
    key = "%08x" % rng.getrandbits(32)
    while key in keymap:
        key = "%08x" % rng.getrandbits(32)
    w = receipt.get(name)
    pt = parent_text(w, d.get("id"))
    json.dump({"key": key, "reply": d.get("text"), "parent": pt,
               "parent_note": None if pt else "parent text not saved; open it by key from the operator",
               "source": source_text(w)}, open(os.path.join(OUT, "packets", key + ".json"), "w"), indent=1)
    t = d.get("done_at") or ""
    keymap[key] = {"file": name, "reply_to": d.get("id"), "done_at": t,
                   "side": "before" if t < "2026-12-08T09:00:00Z" else "after"}
blob = json.dumps(keymap, sort_keys=True, indent=1).encode()
open(os.path.join(OUT, "keymap.json"), "wb").write(blob)
print(len(keymap), hashlib.sha256(blob).hexdigest())

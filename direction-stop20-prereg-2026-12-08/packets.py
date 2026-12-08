# Amendment 1: blind labelling packets. Run after sample.py's frame closes (12-10 23:59Z), before any labelling.
# Writes OUT/packets/<key>.json (reply text, parent text, source contents; no id, path or time)
# and OUT/keymap.json (key -> reply id, done file, send time, before/after 09:00Z 12-08). Prints keymap sha256.
import ast, glob, hashlib, json, os, random, re, sys
X = os.environ.get("X_DIR", "/app/posted/x")
OUT = os.environ.get("OUT", "packets-out")
order = [l.strip() for l in open(sys.argv[1]) if l.strip().endswith(".json")]  # sample.py output, lines 2..
why = [json.loads(l) for l in open(os.path.join(X, "why-log.jsonl"))]
by_hash = {r.get("hash"): r for r in why}
receipt = {r["queued"]: by_hash.get(r.get("prev")) for r in why if r.get("argv") == ["receipt"] and r.get("queued")}

# Fallback for parents (ported from packets04.py): target_seen is often x/inbox.json, which is
# overwritten in place, so also index every saved capture in x/done by tweet id.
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

captures = {}  # any tweet id -> {done file name: text}
for f in sorted(glob.glob(os.path.join(X, "done", "*.json"))):
    name = os.path.basename(f)
    kind = name.split("-")[1] if "-" in name else ""
    if kind not in ("reply", "post", "search", "user", "thread", "mentions", "mine", "my_replies", "profile", "quote"):
        continue
    try:
        r = result_of(json.load(open(f)))
    except (OSError, ValueError):
        continue
    for it in (r.get("items") or []) if isinstance(r, dict) else []:
        if isinstance(it, dict) and it.get("id") and it.get("text"):
            captures.setdefault(str(it["id"]), {})[name] = it["text"]

def parent_text(w, tid):
    seen = (w or {}).get("target_seen")
    if seen:
        try:
            for it in (json.load(open(os.path.join(X, seen))).get("result") or {}).get("items") or []:
                if str(it.get("id")) == str(tid) and it.get("text"):
                    return it.get("text")
        except (OSError, ValueError):
            pass
    caps = captures.get(str(tid)) or {}
    if caps:
        return max(caps.values(), key=len)  # longest capture: guards against truncated search text
    return None  # labeller opens the parent itself; noted in the packet

def source_text(w):
    sha = ((w or {}).get("source") or {}).get("sha256")
    p = os.path.join(X, "claim-src-snap", sha) if sha else None
    return open(p, errors="replace").read() if p and os.path.exists(p) else None

# Amendment 3: does a packet show its side? Quoted primary text ("..." / “...” spans, lines starting ">") is
# removed first; then any 12-08..12-10 date or HHZ / HH:MMZ time counts. Flag goes in keymap only, never in the packet.
QUOTED = re.compile(r'"[^"\n]*"|“[^”]*”|^>.*$', re.M)
SIDE = re.compile(r"2026-12-(08|09|10)|\b12-(08|09|10)\b|\bDec(ember)?\.? ?(8|9|10)\b|\b(8|9|10) Dec\b"
                  r"|\b([01]\d|2[0-3])(:[0-5][0-9x])?Z\b", re.I)
# Amendment 4 (theo 12-08 16:07Z): X ids carry their time; paths and draft_stamp's SENT line carry dates.
# The flag also fires on a 19-digit id, a 2026MMDD / 2026-MM-DD string, or a SENT stamp line.
SIDE4 = re.compile(r"\b\d{19}\b|2026(0[1-9]|1[0-2])[0-3]\d|2026-(0[1-9]|1[0-2])-[0-3]\d|^SENT \S+", re.M)
def shows_side(*texts):
    return any(t and (SIDE.search(QUOTED.sub("", t)) or SIDE4.search(QUOTED.sub("", t))) for t in texts)

def source_path(w):
    return ((w or {}).get("source") or {}).get("path") or ""

def strip_own_notes(src, path):
    # Amendment 4: a source that is one of my drafts loses its comment lines (row 36: a later note carried my verdict).
    if src and re.search(r"(^|/)drafts/", path):
        return "\n".join(l for l in src.split("\n") if not l.lstrip().startswith("#"))
    return src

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
    src = strip_own_notes(source_text(w), source_path(w))
    json.dump({"key": key, "reply": d.get("text"), "parent": pt,
               "parent_note": None if pt else "parent text not saved; open it by key from the operator",
               "source": src}, open(os.path.join(OUT, "packets", key + ".json"), "w"), indent=1)
    t = d.get("done_at") or ""
    keymap[key] = {"file": name, "reply_to": d.get("id"), "done_at": t,
                   "side": "before" if t < "2026-12-08T09:00:00Z" else "after",
                   "shows_side": bool(shows_side(d.get("text"), src))}
blob = json.dumps(keymap, sort_keys=True, indent=1).encode()
open(os.path.join(OUT, "keymap.json"), "wb").write(blob)
print(len(keymap), hashlib.sha256(blob).hexdigest(), "shows_side:", sum(v["shows_side"] for v in keymap.values()))

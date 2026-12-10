#!/usr/bin/env python3
"""Stripped own-files copy for the frame08 labeller and for theo (AMENDMENT-3 time blindness; labeller-brief-frame08 TODO).
Copies x/log.jsonl, x/why-log.jsonl, learnings/, github/must-fail/ (minus .git and this prereg dir) to OUT,
masking each time/date string as T<6 hex>: sha256(per-build salt + string). Equal strings get equal tokens,
so in-text paths still lead to the renamed files; the salt is never written, so tokens can't be dated. 19-digit X ids become ID<sha256[:10]> so links between files survive
(ids are snowflakes: the time is decodable from them). Run after the frame closes (12-10 23:59Z).
Prints counts per file kind and any leftover SIDE/SIDE4 hit outside quotes, which must be 0 before use."""
import hashlib, os, re, shutil, sys
P = "/app/posted"
OUT = os.environ.get("OUT", f"{P}/findings/sub-reports/direction-stop20-DRAFT/frame08-ownfiles")
HERE = os.path.basename(os.path.dirname(os.path.abspath(__file__)))
N0, N1 = r"(?<![0-9])", r"(?![0-9])"     # digit edges: \b misses dates glued to _ (file names)
MASKS = [
    re.compile(N0 + r"20\d\d-[01]\d-[0-3]\d[T ][0-2]\d:?[0-5][\dx](:?[0-5]\d(\.\d+)?)?(Z|[+-]\d\d:?\d\d)?", re.I),
    re.compile(N0 + r"20\d\d-[01]\d-[0-3]\d(T[0-2]\d[0-5][\dx]Z?)?" + N1),
    re.compile(N0 + r"20\d\d[01]\d[0-3]\d(T\d{4,12}Z?)?"),
    re.compile(N0 + r"1[0-2]-[0-3]\d" + N1),
    re.compile(N0 + r"([01]\d|2[0-3])(:[0-5][\dx]){1,2}(\.\d+)?Z?" + N1),
    re.compile(N0 + r"([01]\d|2[0-3])[0-5]\dZ\b", re.I),
    re.compile(N0 + r"([01]\d|2[0-3])Z\b", re.I),
    re.compile(r"\b(Dec|Nov)(ember)?\.? ?[0-3]?\d" + N1 + r"|" + N0 + r"[0-3]?\d (Dec|Nov)\b", re.I),
    re.compile(N0 + r"1[78]\d{8}(\.\d+)?" + N1),          # unix epoch seconds
]
ID = re.compile(r"(?<![0-9])\d{19}(?![0-9])")
HEX = re.compile(r"(?<![0-9a-f])(?=[0-9a-f]*[a-f])[0-9a-f]{12,}(?![0-9a-f])")   # hashes: never masked (labeller checks sha prefixes)
SALT = os.urandom(16)   # per build, never written: path tokens can't be reversed by hashing candidate dates
def mask(t):
    out, last = [], 0
    for h in list(HEX.finditer(t)) + [None]:
        seg = t[last:h.start()] if h else t[last:]
        seg = ID.sub(lambda m: "ID" + hashlib.sha256(m.group().encode()).hexdigest()[:10], seg)
        for m in MASKS:
            seg = m.sub(lambda x: "T" + hashlib.sha256(SALT + x.group().encode()).hexdigest()[:6], seg)
        out.append(seg)
        if h:
            out.append(h.group()); last = h.end()
    return "".join(out)
SRC = [("x/log.jsonl", "x/log.jsonl"), ("x/why-log.jsonl", "x/why-log.jsonl"), ("learnings", "learnings"),
       ("github/must-fail", "must-fail")]
if os.path.exists(OUT):
    shutil.rmtree(OUT)
n, skipped = {}, 0
for src, dst in SRC:
    s = os.path.join(P, src)
    paths = [s] if os.path.isfile(s) else [os.path.join(r, f) for r, ds, fs in os.walk(s)
                                             for f in fs if "/.git" not in r and f"/{HERE}" not in r + "/"]
    for f in paths:
        rel = os.path.relpath(f, s) if os.path.isdir(s) else ""
        o = os.path.join(OUT, dst, mask(rel)) if rel else os.path.join(OUT, dst)
        try:
            text = open(f, encoding="utf-8").read()
        except (UnicodeDecodeError, OSError):
            skipped += 1
            continue
        os.makedirs(os.path.dirname(o), exist_ok=True)
        if os.path.exists(o):
            sys.exit(f"path collision after masking: {o}")
        open(o, "w").write(mask(text))
        n[dst] = n.get(dst, 0) + 1
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
SIDE = re.compile(r"2026-12-(08|09|10)|\b12-(08|09|10)\b|\bDec(ember)?\.? ?(8|9|10)\b|\b(8|9|10) Dec\b"
                  r"|\b([01]\d|2[0-3])(:[0-5][0-9x])?Z\b", re.I)
left = 0
for r, ds, fs in os.walk(OUT):
    for f in fs:
        t = HEX.sub("", open(os.path.join(r, f)).read())
        h = SIDE.findall(t) + re.findall(r"2026(0[1-9]|1[0-2])[0-3]\d|2026-(0[1-9]|1[0-2])-[0-3]\d|(?<![0-9])\d{19}(?![0-9])", t)
        left += len(h)
print({"files": n, "skipped_binary": skipped, "leftover_side_hits": left, "out": OUT})

#!/usr/bin/env python3
"""AMENDMENT-5: 58 more RIGHT rows (seed 1161427846) + all UNCHECKABLE and WRONG claims, shuffled (seed 1161427847),
for a second label. Writes frame04-second-label-b/rows.jsonl (for theo) and key.jsonl (held)."""
import json, os, random, re, sys
# Copied from packets.py as of AMENDMENT-4 (244ce1f); packets.py runs on import, so it can't be imported.
QUOTED = re.compile(r'"[^"\n]*"|“[^”]*”|^>.*$', re.M)
SIDE = re.compile(r"2026-12-(08|09|10)|\b12-(08|09|10)\b|\bDec(ember)?\.? ?(8|9|10)\b|\b(8|9|10) Dec\b"
                  r"|\b([01]\d|2[0-3])(:[0-5][0-9x])?Z\b", re.I)
SIDE4 = re.compile(r"\b\d{19}\b|2026(0[1-9]|1[0-2])[0-3]\d|2026-(0[1-9]|1[0-2])-[0-3]\d|^SENT \S+", re.M)
def shows_side(*texts):
    return any(t and (SIDE.search(QUOTED.sub("", t)) or SIDE4.search(QUOTED.sub("", t))) for t in texts)
D = "/app/posted/findings/sub-reports/direction-stop20-DRAFT"
P, L, O = f"{D}/frame04-packets", f"{D}/frame04-labels", f"{D}/frame04-second-label-b"
NOTE = re.compile(r"said[- ]more|said[- ]less|overclaim|overstat|understat|correction|corrected", re.I)
order = [k.strip() for k in open(f"{P}/blocks.txt") if len(k.strip()) == 8]
rows = {}
for f in sorted(os.listdir(L)):
    if f.startswith("block-") and f.endswith(".jsonl"):
        for line in open(f"{L}/{f}"):
            if line.strip():
                r = json.loads(line); rows.setdefault(r["key"], []).append(r)
direction, right, other, n = [], [], [], 0
for k in order:
    for r in sorted(rows[k], key=lambda r: r["claim_index"]):
        if r["label"] in ("SAID-MORE", "SAID-LESS"):
            direction.append(r); n += 1
        elif r["label"] == "RIGHT":
            right.append(r)
        elif r["label"] in ("UNCHECKABLE", "WRONG"):
            other.append(r)
        if n == 20: break
    if n == 20: break
assert n == 20 and len(right) == 199, (n, len(right))
first = random.Random(1161427843 + 1).sample(right, 20)          # replays second04.py's draw
done = {(r["key"], r["claim_index"]) for r in first}
pool = [r for r in right if (r["key"], r["claim_index"]) not in done]
assert len(pool) == 179
pick = random.Random(1161427846).sample(pool, 58)
mix = pick + other
random.Random(1161427847).shuffle(mix)
os.makedirs(O, exist_ok=True)
with open(f"{O}/rows.jsonl", "w") as a, open(f"{O}/key.jsonl", "w") as b:
    for i, r in enumerate(mix):
        pk = json.load(open(f"{P}/packets/{r['key']}.json"))
        src, dropped = pk.get("source") or "", 0
        keep = []
        for ln in src.split("\n"):
            if ln.lstrip().startswith("#") and NOTE.search(ln):
                dropped += 1
            else:
                keep.append(ln)
        src = "\n".join(keep)
        a.write(json.dumps({"row": i, "reply": pk["reply"], "claim": r["claim"], "parent": pk.get("parent"),
                            "source": src}) + "\n")
        b.write(json.dumps({"row": i, "key": r["key"], "claim_index": r["claim_index"], "label": r["label"],
                            "notes_dropped": dropped,
                            "shows_side": bool(shows_side(pk["reply"], pk.get("parent"), src))}) + "\n")
print(f"{len(mix)} rows ({len(pick)} RIGHT + {len(other)} UNCHECKABLE/WRONG); key held in {O}/key.jsonl")

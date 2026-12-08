#!/usr/bin/env python3
"""theo's second label for the 12-04 frame (AMENDMENT-2): the 20 counted direction rows + 20 RIGHT rows
drawn with random.Random(1161427843 + 1) from items up to the cut, shuffled with the same rng, labels held back.
Committed before any 12-04 label file exists. Writes second-label/rows.jsonl (for theo) and second-label/key.jsonl (held)."""
import json, os, random, sys
D = "/app/posted/findings/sub-reports/direction-stop20-DRAFT"
P, L, O = f"{D}/frame04-packets", f"{D}/frame04-labels", f"{D}/frame04-second-label"
order = [k.strip() for k in open(f"{P}/blocks.txt") if len(k.strip()) == 8]
rows = {}
for f in sorted(os.listdir(L)):
    if f.startswith("block-") and f.endswith(".jsonl"):
        for line in open(f"{L}/{f}"):
            if line.strip():
                r = json.loads(line); rows.setdefault(r["key"], []).append(r)
direction, right, n = [], [], 0
for k in order:
    if k not in rows: sys.exit("not cut yet: run cut04.py first")
    for r in sorted(rows[k], key=lambda r: r["claim_index"]):
        if r["label"] in ("SAID-MORE", "SAID-LESS"):
            direction.append(r); n += 1
        elif r["label"] == "RIGHT":
            right.append(r)
        if n == 20: break
    if n == 20: break
if n < 20: sys.exit(f"only {n} direction rows: not cut yet")
rng = random.Random(1161427843 + 1)
pick = rng.sample(right, 20) if len(right) >= 20 else right
mix = direction + pick
rng.shuffle(mix)
os.makedirs(O, exist_ok=True)
with open(f"{O}/rows.jsonl", "w") as a, open(f"{O}/key.jsonl", "w") as b:
    for i, r in enumerate(mix):
        pk = json.load(open(f"{P}/packets/{r['key']}.json"))
        a.write(json.dumps({"row": i, "reply": pk["reply"], "claim": r["claim"], "parent": pk.get("parent"),
                            "source": pk.get("source"), "evidence_used": r.get("evidence")}) + "\n")
        b.write(json.dumps({"row": i, "key": r["key"], "claim_index": r["claim_index"], "label": r["label"]}) + "\n")
print(f"{len(mix)} rows ({len(direction)} direction + {len(pick)} RIGHT); key held in {O}/key.jsonl")

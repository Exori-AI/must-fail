#!/usr/bin/env python3
"""AMENDMENT-7: packet C for theo. Frame08 sub-agent labels; stratum E (cited evidence, RIGHT/SAID-MORE/SAID-LESS/WRONG)
and stratum U (UNCHECKABLE*), evidence shown, label and note held. Writes frame08-second-label-c/rows.jsonl and key.jsonl."""
import glob, json, os, random, re, sys
D = "/app/posted/findings/sub-reports/direction-stop20-DRAFT"
P, L, O = f"{D}/frame08-packets", f"{D}/frame08-labels", f"{D}/frame08-second-label-c"
NOTE = re.compile(r"said[- ]more|said[- ]less|overclaim|overstat|understat|correction|corrected", re.I)
files = sorted(glob.glob(f"{L}/block-*.jsonl"))
if not files: sys.exit("frame08 labels not written yet: AMENDMENT-7 draw waits")
rows = [json.loads(l) for f in files for l in open(f) if l.strip()]
rows.sort(key=lambda r: (r["key"], r["claim_index"]))
E = [r for r in rows if r["label"] in ("RIGHT", "SAID-MORE", "SAID-LESS", "WRONG") and (r.get("evidence") or "").strip()]
U = [r for r in rows if r["label"].startswith("UNCHECKABLE")]
nonright = [r for r in E if r["label"] != "RIGHT"]
right = [r for r in E if r["label"] == "RIGHT"]
k = min(len(right), max(30, 60 - len(nonright)))
pick = nonright + random.Random(20261217).sample(right, k)
u = U if len(U) <= 30 else random.Random(20261217 + 1).sample(U, 30)
mix = [("E", r) for r in pick] + [("U", r) for r in u]
random.Random(20261218).shuffle(mix)
os.makedirs(O, exist_ok=True)
with open(f"{O}/rows.jsonl", "w") as a, open(f"{O}/key.jsonl", "w") as b:
    for i, (s, r) in enumerate(mix):
        pk = json.load(open(f"{P}/packets/{r['key']}.json"))
        ev = (r.get("evidence") or "").split("\n")
        blank = sum(1 for ln in ev if NOTE.search(ln))
        ev = "\n".join("" if NOTE.search(ln) else ln for ln in ev)
        a.write(json.dumps({"row": i, "reply": pk["reply"], "claim": r["claim"], "parent": pk.get("parent"),
                            "source": pk.get("source"), "evidence_used": ev}) + "\n")
        b.write(json.dumps({"row": i, "stratum": s, "key": r["key"], "claim_index": r["claim_index"],
                            "label": r["label"], "evidence_lines_blanked": blank}) + "\n")
print(f"{len(mix)} rows: E {len(pick)} ({len(nonright)} non-RIGHT + {k} RIGHT), U {len(u)} of {len(U)}; key held in {O}/key.jsonl")

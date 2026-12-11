#!/usr/bin/env python3
"""Count the frame08 (12-08..10) labels in seeded order and cut at the 20th direction row (AMENDMENT-2).
cut04.py with the two paths changed, nothing else; committed before its first run. Labeller never runs this."""
import json, os, sys, hashlib, math
D = "/app/posted/findings/sub-reports/direction-stop20-DRAFT"
P, L = f"{D}/frame08-packets", f"{D}/frame08-labels"
order = [k.strip() for k in open(f"{P}/blocks.txt") if len(k.strip()) == 8]
rows = {}
for f in sorted(os.listdir(L)) if os.path.isdir(L) else []:
    if f.startswith("block-") and f.endswith(".jsonl"):
        for line in open(f"{L}/{f}"):
            if line.strip():
                r = json.loads(line); rows.setdefault(r["key"], []).append(r)
DIR = {"SAID-MORE", "SAID-LESS"}
sm = sl = 0; beside = {}; used_keys = []; srcs = set(); after = []; done_items = 0; cut = None
for i, k in enumerate(order):
    if k not in rows:
        break  # unlabelled item: stop here (short block -> label the next one)
    done_items += 1
    pk = json.load(open(f"{P}/packets/{k}.json"))
    for r in sorted(rows[k], key=lambda r: r["claim_index"]):
        if cut is not None:
            after.append((k, r["label"])); continue
        if r["label"] in DIR:
            sm += r["label"] == "SAID-MORE"; sl += r["label"] == "SAID-LESS"
            used_keys.append(k)
            srcs.add(hashlib.sha256((pk.get("source") or f"none:{k}").encode()).hexdigest()[:12])
            if sm + sl == 20: cut = (i, k)
        elif r["label"] not in ("RIGHT", "NO-CLAIM", "METHOD-OK"):
            beside[r["label"]] = beside.get(r["label"], 0) + 1
    if cut: break
def tail(x, n=20): return sum(math.comb(n, j) for j in range(x, n + 1)) / 2 ** n
print(f"items labelled in order: {done_items} (cap 150)")
print(f"SAID-MORE {sm}  SAID-LESS {sl}  direction rows {sm+sl}")
print(f"beside the count (not in the 20): {beside}")
if cut is None:
    print("NOT YET 20: label the next block" if done_items < 150 else "INCOMPLETE: cap reached, no call")
    sys.exit(0)
print(f"cut at item {cut[0]} ({cut[1]}); rows after the cut in that reply, labelled not counted: {after}")
print(f"distinct replies {len(set(used_keys))}, distinct sources {len(srcs)} (no-source items count once each)")
for name, x in (("SAID-MORE", sm), ("SAID-LESS", sl)):
    print(f"{name} {x} of 20, line 15, margin {x-15}, one-sided p(>= {x} | 0.5) = {tail(x):.4f}")
print("CALL:", "I overclaim" if sm >= 15 else "I underclaim" if sl >= 15 else
      "no direction shown (NOT 'no lean'; see AMENDMENT-2 intervals). Two-sided false-call rate 4.1%.")

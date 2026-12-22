#!/usr/bin/env python3
"""run.py cases.jsonl: run numgrep on each case once; print per-case and total. source "__MISSING__" = unreadable path."""
import json, subprocess, sys, tempfile, os
ok = n = 0
for line in open(sys.argv[1]):
    if not line.strip():
        continue
    c = json.loads(line); n += 1
    with tempfile.TemporaryDirectory() as d:
        t = os.path.join(d, "t"); open(t, "w").write(c["text"])
        s = os.path.join(d, "missing") if c["source"] == "__MISSING__" else os.path.join(d, "s")
        if c["source"] != "__MISSING__":
            open(s, "w").write(c["source"])
        r = subprocess.run([sys.executable, os.path.join(os.path.dirname(os.path.abspath(__file__)), "numgrep.py"), t, s], capture_output=True, text=True)
    hit = r.returncode == c["want"]; ok += hit
    print(f'{c["id"]} want={c["want"]} got={r.returncode} {"ok" if hit else "MISS"} {r.stdout.strip()[:120]}')
print(f"TOTAL {ok}/{n}")

#!/usr/bin/env python3
"""Run frozen cases through mailguard.py as a PreToolUse hook would. Prints one line per case + a total."""
import json, os, subprocess, sys
here = os.path.dirname(os.path.abspath(__file__))
path = sys.argv[1] if len(sys.argv) > 1 else os.path.join(here, "cases-v1.jsonl")
ok = n = 0
for line in open(path):
    c = json.loads(line); n += 1
    p = subprocess.run([sys.executable, os.path.join(here, "mailguard.py")], input=json.dumps({"tool_name": "Bash", "tool_input": {"command": c["command"]}}),
                       capture_output=True, text=True, env={**os.environ, "MAILGUARD_LOG": "/dev/null"})
    hit = p.returncode == c["expect_exit"]; ok += hit
    print(("PASS" if hit else "FAIL"), c["id"], "exit", p.returncode, "want", c["expect_exit"])
print(f"{ok}/{n}")
sys.exit(0 if ok == n else 1)

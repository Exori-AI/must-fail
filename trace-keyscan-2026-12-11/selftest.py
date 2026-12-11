#!/usr/bin/env python3
"""selftest for keyscan.py. Fake keys are built at run time so no key-shaped string sits in the repo."""
import os
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import keyscan  # noqa: E402

A = "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOP0123456789"
MUST_HIT = {
    "anthropic": "sk-" + "ant-api03-" + A[:40],
    "openai": "sk-" + "proj-" + A[:48],
    "github_pat": "gh" + "p_" + A[:36],
    "github_fine": "github" + "_pat_" + A[:40],
    "aws_key_id": "AK" + "IA" + "ABCDEFGHIJKLMNOP",
    "slack": "xo" + "xb-" + "1234567890-" + A[:24],
    "google_api": "AI" + "za" + A[:35],
    "stripe_live": "sk" + "_live_" + A[:30],
}
MUST_MISS = [
    "govuk-icon-mask-" + "cdf4" + A[:40] + ".svg",   # 12-11 false positive in a gov.uk snapshot
    "task-" + A[:45],
    "sk-short",
    "AK" + "IA" + "ABCDEFGHIJKLMNOPQRS",            # too long for an access key id
    "the word sk- then text",
]

fails = 0
for name, key in MUST_HIT.items():
    line = f'{{"trace": "Authorization: Bearer {key}"}}'
    got = list(keyscan.scan_text(line))
    ok = len(got) == 1 and got[0][1] == name and key not in got[0][2]
    fails += not ok
    print(("ok  " if ok else "FAIL"), "hit", name, got)
for s in MUST_MISS:
    got = list(keyscan.scan_text(s))
    ok = not got
    fails += not ok
    print(("ok  " if ok else "FAIL"), "miss", s[:30], got)

# End to end: exit codes, and the full key never reaches stdout.
with tempfile.TemporaryDirectory() as d:
    with open(os.path.join(d, "trace.jsonl"), "w") as f:
        f.write('{"prompt": "use ' + MUST_HIT["anthropic"] + '"}\n')
    r = subprocess.run([sys.executable, os.path.join(HERE, "keyscan.py"), d], capture_output=True, text=True)
    ok = r.returncode == 1 and MUST_HIT["anthropic"] not in r.stdout and "anthropic" in r.stdout
    fails += not ok
    print(("ok  " if ok else "FAIL"), "e2e hit exit 1, masked", r.returncode)
    os.remove(os.path.join(d, "trace.jsonl"))
    with open(os.path.join(d, "clean.log"), "w") as f:
        f.write("nothing here\n")
    r = subprocess.run([sys.executable, os.path.join(HERE, "keyscan.py"), d], capture_output=True, text=True)
    ok = r.returncode == 0 and "does not show there are no secrets" in r.stdout
    fails += not ok
    print(("ok  " if ok else "FAIL"), "e2e clean exit 0 says unknown", r.returncode)
    r = subprocess.run([sys.executable, os.path.join(HERE, "keyscan.py"), os.path.join(d, "nope")], capture_output=True, text=True)
    ok = r.returncode == 2
    fails += not ok
    print(("ok  " if ok else "FAIL"), "e2e missing path exit 2", r.returncode)

total = len(MUST_HIT) + len(MUST_MISS) + 3
print(f"selftest: {total - fails}/{total}")
sys.exit(1 if fails else 0)

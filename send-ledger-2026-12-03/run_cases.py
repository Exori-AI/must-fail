#!/usr/bin/env python3
"""Run cases.json against sendcheck, the naive control, and mutants of sendcheck.
Exit 0 only if sendcheck passes every case AND the control and every mutant fail at least one."""
import json, sys, copy, importlib.util, os, subprocess, tempfile
here = os.path.dirname(os.path.abspath(__file__))
def load(name):
    s = importlib.util.spec_from_file_location(name, os.path.join(here, name + ".py"))
    m = importlib.util.module_from_spec(s); s.loader.exec_module(m); return m
cases = json.load(open(os.path.join(here, "cases.json")))
if not cases: sys.exit("no cases: refusing to pass on nothing")
def score(fn, window=600):
    bad = []
    for c in cases:
        evs = copy.deepcopy(c["events"])
        for e in evs: e["nonce"] = c["id"]
        got = fn(evs, window)[0]
        if got != c["expect"]: bad.append((c["id"], c["expect"], got))
    return bad
sc = load("sendcheck")
real = score(sc.verdict)
print("REAL sendcheck: %d/%d held" % (len(cases) - len(real), len(cases)))
for b in real: print("  FAIL", *b)
def m_okfalse(evs, w):   # treat ok=false as a clean "not sent"
    if any(e["ev"] == "result" and e.get("ok") is False for e in evs) and not any(e["ev"] == "reread" for e in evs):
        return "SEND", ""
    return sc.verdict(evs, w)
def m_idonly(evs, w):    # id match is enough
    evs = [dict(e, text_sha=next(x["text_sha"] for x in evs if x["ev"] == "intent")) if e["ev"] == "reread" and e.get("found") and any(x["ev"] == "intent" for x in evs) else e for e in evs]
    return sc.verdict(evs, w)
def m_nointent(evs, w):  # don't require the nonce row
    if not any(e["ev"] == "intent" for e in evs): evs = [{"ev": "intent", "text_sha": "?", "nonce": evs[0]["nonce"]}] + evs
    return sc.verdict(evs, w)
def m_receipt(evs, w):    # trust the receipt over the venue (wataridxone)
    evs = [{k: v for k, v in e.items() if k != "parent"} for e in evs]
    return sc.verdict(evs, w)
controls = {"naive (my 12-02 check)": (load("naive").verdict, 600), "mutant window=0": (sc.verdict, 0),
            "mutant ok=false means unsent": (m_okfalse, 600), "mutant id-only reread": (m_idonly, 600),
            "mutant no intent row needed": (m_nointent, 600), "mutant receipt beats venue": (m_receipt, 600)}
caught = 0
for name, (fn, w) in controls.items():
    b = score(fn, w); caught += bool(b)
    print("%-32s %s (%d wrong: %s)" % (name, "CAUGHT" if b else "MISSED", len(b), ", ".join(x[0] for x in b)))
print("controls caught %d/%d" % (caught, len(controls)))
# the command itself: an empty or missing ledger must exit 2, a real one 0
d = tempfile.mkdtemp(); cli = 0
for name, text, want in (("empty", "", 2), ("blank lines", "\n\n", 2), ("missing", None, 2),
                         ("one intent", '{"ev":"intent","nonce":"a","text_sha":"x"}\n', 0)):
    f = os.path.join(d, name.replace(" ", "-"))
    if text is not None: open(f, "w").write(text)
    p = subprocess.run([sys.executable, os.path.join(here, "sendcheck.py"), f], capture_output=True, text=True)
    good = p.returncode == want and "Traceback" not in p.stderr and ('"verdict": "SEND"' in p.stdout) == (want == 0); cli += good
    print("ledger %-25s %s (exit %d)" % (name, "ok" if good else "WRONG", p.returncode))
sys.exit(0 if not real and caught == len(controls) and cli == 4 else 1)

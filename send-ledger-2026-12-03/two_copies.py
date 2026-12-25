#!/usr/bin/env python3
"""Two copies of one job start at the same moment. Does sendcheck stop the second post? It can't: it only reads.
Rows A-D are described in PREDICTION-two-copies.md. The platform is a local file; nothing is sent anywhere.
Exit 0 = the claim file held (B and D posted exactly once every round) and the test can see a double post (A and C did)."""
import json, multiprocessing as mp, os, sys, tempfile
here = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, here)
import sendcheck
ROUNDS = int(sys.argv[1]) if len(sys.argv) > 1 else 200

def add(path, row):   # one write in append mode, so two copies can't cut each other's line
    fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_APPEND)
    os.write(fd, (json.dumps(row) + "\n").encode()); os.close(fd)

def claim(d, job):    # the system lets exactly one process create the file
    try:
        os.close(os.open(os.path.join(d, job + ".claim"), os.O_CREAT | os.O_EXCL)); return True
    except FileExistsError:
        return False

def copy(d, job, use_claim, gate):
    ledger = os.path.join(d, "ledger")
    if gate: gate.wait()
    if use_claim and not claim(d, job): return
    add(ledger, {"ev": "intent", "nonce": job, "text_sha": "x"})
    evs = [e for e in map(json.loads, open(ledger)) if e["nonce"] == job]
    if sendcheck.verdict(evs, 600)[0] != "SEND": return
    add(ledger, {"ev": "attempt", "nonce": job, "at": 1})
    add(os.path.join(d, "platform"), {"job": job})
    add(ledger, {"ev": "result", "nonce": job, "ok": True, "id": 1})

def rounds(use_claim, own_name, together):
    seen = {0: 0, 1: 0, 2: 0}
    for _ in range(ROUNDS):
        with tempfile.TemporaryDirectory() as d:
            gate = mp.Barrier(2) if together else None
            ps = [mp.Process(target=copy, args=(d, "job%d" % i if own_name else "job", use_claim, gate)) for i in (1, 2)]
            for p in ps:
                p.start()
                if not together: p.join()
            for p in ps: p.join()
            if any(p.exitcode for p in ps): sys.exit("a copy crashed: nothing to report")
            f = os.path.join(d, "platform")
            seen[len(open(f).readlines()) if os.path.exists(f) else 0] += 1
    return seen

if __name__ == "__main__":
    got = {}
    for row, args in {"A sendcheck alone": (False, False, True), "B claim file first": (True, False, True),
                      "C claim, own names": (True, True, True), "D one after another": (False, False, False)}.items():
        got[row[0]] = s = rounds(*args)
        print("%-20s posted twice %3d, once %3d, never %3d, of %d" % (row, s[2], s[1], s[0], ROUNDS))
    sys.exit(0 if got["B"][1] == got["D"][1] == ROUNDS and got["A"][2] and got["C"][2] else 1)

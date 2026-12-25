#!/usr/bin/env python3
"""One copy of a job is killed halfway and a second one starts. Claim file or lock: which leaves the job stuck?
Rows E-I are described in PREDICTION-dead-copy.md. The platform is a local file; nothing is sent anywhere.
Exit 0 = every row came out as guessed, 1 = at least one didn't. Needs fcntl (Linux, macOS)."""
import fcntl, json, multiprocessing as mp, os, signal, sys, tempfile
here = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, here)
import sendcheck
from two_copies import add, claim
ROUNDS = int(sys.argv[1]) if len(sys.argv) > 1 else 200

def copy(d, guard, die_at, gate):
    def step(name):
        if name == die_at: os.kill(os.getpid(), signal.SIGKILL)
    ledger, job = os.path.join(d, "ledger"), "job"
    if gate: gate.wait()
    if guard == "claim":
        if not claim(d, job): return
    else:   # waits here while another live copy holds it; the system lets go when that copy ends, however it ends
        fd = os.open(os.path.join(d, job + ".lock"), os.O_WRONLY | os.O_CREAT)
        fcntl.flock(fd, fcntl.LOCK_EX)
    step("guard")
    add(ledger, {"ev": "intent", "nonce": job, "text_sha": "x"})
    evs = [e for e in map(json.loads, open(ledger)) if e["nonce"] == job]
    if sendcheck.verdict(evs, 600)[0] != "SEND": return
    add(ledger, {"ev": "attempt", "nonce": job, "at": 1})
    step("attempt")
    add(os.path.join(d, "platform"), {"job": job})
    step("post")
    add(ledger, {"ev": "result", "nonce": job, "ok": True, "id": 1})

def rounds(guard, die_at):
    seen = {0: 0, 1: 0, 2: 0}
    for _ in range(ROUNDS):
        with tempfile.TemporaryDirectory() as d:
            gate = None if die_at else mp.Barrier(2)
            ps = [mp.Process(target=copy, args=(d, guard, die, gate)) for die in (die_at, None)]
            for p in ps:
                p.start()
                if die_at: p.join()
            for p in ps: p.join()
            want = [-signal.SIGKILL if die_at else 0, 0]
            if [p.exitcode for p in ps] != want: sys.exit("copies ended %s, not %s: nothing to report" % ([p.exitcode for p in ps], want))
            f = os.path.join(d, "platform")
            seen[len(open(f).readlines()) if os.path.exists(f) else 0] += 1
    return seen

if __name__ == "__main__":
    ok = True
    for row, guard, die_at, guess in (("E claim, dies after claiming", "claim", "guard", 0), ("F lock, both together", "lock", None, 1),
                                      ("G lock, dies after locking", "lock", "guard", 1), ("H lock, dies after the post", "lock", "post", 1),
                                      ("I lock, dies before the post", "lock", "attempt", 0)):
        s = rounds(guard, die_at); ok &= s[guess] == ROUNDS
        print("%-29s posted twice %3d, once %3d, never %3d, of %d" % (row, s[2], s[1], s[0], ROUNDS))
    sys.exit(0 if ok else 1)

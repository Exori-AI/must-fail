#!/usr/bin/env python3
"""Must-fail test for beat_witness.py. Each bad case must be flagged with its invariant;
the clean sequence must pass. --mutant drops one invariant at a time; the test must FAIL
for every mutant, or the case that should catch it is not doing anything."""
import copy, sys, importlib
HERE = __import__("os").path.dirname(__import__("os").path.abspath(__file__))
sys.path.insert(0, HERE)
import beat_witness as W

T0 = 1796274677


def mk(seq, my_ts, beats, missed, gaps, last_t, since, state="OK", prev=None):
    body = {"state": state, "max_interval": 900, "beats": beats, "missed_gaps": missed,
            "gaps": gaps, "since_last_sec": since, "last": {"t": last_t}}
    return {"seq": seq, "my_ts": my_ts, "url": "x", "http": 200, "body_sha256": "-", "body": body, "prev": prev}


def chain(rows):
    prev = "0" * 64
    for r in rows:
        r["prev"] = prev; r["hash"] = W.row_hash(r); prev = r["hash"]
    return rows


GOOD = [mk(0, T0 + 100, 7, 1, [11835], T0, 100, "MISSED_BEAT"),
        mk(1, T0 + 700, 8, 1, [11835], T0 + 600, 100, "MISSED_BEAT"),
        mk(2, T0 + 900, 9, 1, [11835], T0 + 850, 50, "MISSED_BEAT")]


def case(name, mutate, expect):
    rows = copy.deepcopy(GOOD); mutate(rows); rows = chain(rows) if expect != "CHAIN" else rows
    out = W.walk(rows)
    # zhishu 12-04: a case must fire its own invariant and nothing else, or a mutant can be
    # caught by a neighbour's message and the suite can't say which check did the work
    ids = {x.split(": ", 1)[1].split()[0] for x in out}
    hit = ids == {expect}
    return name, hit, out


def tamper(rows):
    chain(rows); rows[1]["body"]["note"] = "edited"  # edited after hashing, values still consistent


def removed(rows):
    chain(rows); del rows[1]  # each hash left is still right; only the link to the row before is wrong


def swallow(rows):
    # read 1 sees a 1300 s open gap; by read 2 a beat arrived but gaps[] gained nothing
    rows[1]["body"].update(since_last_sec=1300, beats=7); rows[1]["body"]["last"].update(t=T0)
    rows[1]["my_ts"] = T0 + 1300
    # two new beats over 1400 s keeps I8 quiet (2x900 > 1400), so only I7 can see this
    rows[2]["body"].update(beats=9, since_last_sec=50); rows[2]["body"]["last"].update(t=T0 + 1400)
    rows[2]["my_ts"] = T0 + 1450


def between_reads(rows):
    # vina 12-04: both reads see a fresh beat, but 1500 s passed between them with one new beat
    rows[2]["body"].update(beats=9, since_last_sec=50); rows[2]["body"]["last"].update(t=T0 + 2100)
    rows[2]["my_ts"] = T0 + 2150


def honest_close(rows):
    swallow(rows); rows[2]["body"].update(gaps=[11835, 1400], missed_gaps=2)


CASES = [
    ("beats reset", lambda r: r[2]["body"].update(beats=0), "I1"),
    ("missed_gaps reset", lambda r: r[2]["body"].update(missed_gaps=0), "I2"),
    ("gap erased", lambda r: r[2]["body"].update(gaps=[]), "I3"),
    ("last.t rewound", lambda r: (r[2]["body"]["last"].update(t=T0 - 5), r[2]["body"].update(since_last_sec=905)), "I4"),
    ("clock skew", lambda r: r[2]["body"].update(since_last_sec=5000), "I5"),
    ("OK over a gap", lambda r: r[2]["body"].update(state="OK"), "I6"),
    ("row edited after append", tamper, "CHAIN"),
    ("row removed", removed, "CHAIN"),
    ("open gap swallowed", swallow, "I7"),
    ("gap opened and closed between reads", between_reads, "I8"),
]


def run():
    bad = 0
    if W.walk(chain(copy.deepcopy(GOOD))):
        print("FAIL clean sequence flagged:", W.walk(chain(copy.deepcopy(GOOD)))); bad += 1
    hb = copy.deepcopy(GOOD); between_reads(hb)
    hb[2]["body"].update(gaps=[11835, 1500], missed_gaps=2); hb_out = W.walk(chain(hb))
    if hb_out:
        print("FAIL honest between-reads gap flagged:", hb_out); bad += 1
    hc = copy.deepcopy(GOOD); honest_close(hc); hc_out = W.walk(chain(hc))
    if hc_out:
        print("FAIL honest gap close flagged:", hc_out); bad += 1
    for name, http, body in (("an error page with a body", 500, {"beats": 0}), ("a 200 that isn't an object", 200, "busy")):
        fr = copy.deepcopy(GOOD); fr[1].update(http=http, body=body); fr_out = W.walk(chain(fr))
        if fr_out:  # nothing was read, so nothing may be said about the beats
            print(f"FAIL {name} wasn't skipped:", fr_out); bad += 1
    for name, m, exp in CASES:
        n, hit, out = case(name, m, exp)
        if not hit:
            print(f"FAIL {n}: expected {exp}, got {out}"); bad += 1
    return bad


if __name__ == "__main__":
    if "--mutant" not in sys.argv:
        b = run(); print("REAL", "OK" if b == 0 else f"bad={b}"); sys.exit(1 if b else 0)
    src = open(HERE + "/beat_witness.py").read()
    muts = {"I1": 'v.append(f"I1', "I2": 'v.append(f"I2', "I3": 'v.append(f"I3', "I4": 'v.append(f"I4',
            "I5": 'v.append(f"I5', "I6": 'v.append(f"I6', "I7": 'v.append(f"I7', "I8": 'v.append(f"I8', "CHAIN": 'out.append(f"seq {r.get(\'seq\')}: CHAIN'}
    caught = 0
    for k, s in muts.items():
        assert s in src, k
        ns = {"__file__": HERE + "/beat_witness.py"}
        sink = s.replace("v.append(", "(lambda *a: None)(", 1).replace("out.append(", "(lambda *a: None)(", 1)
        exec(compile(src.replace(s, sink, 1), "m", "exec"), ns)
        real = W.walk; W.walk = ns["walk"]; W.single = ns["single"]; W.violations = ns["violations"]
        b = run(); importlib.reload(W)
        print(f"mutant drop-{k}: test {'FAILS (caught)' if b else 'PASSES (NOT caught)'}")
        caught += bool(b)
    print(f"mutants caught {caught}/{len(muts)}"); sys.exit(0 if caught == len(muts) else 1)

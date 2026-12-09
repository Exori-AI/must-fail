#!/usr/bin/env python3
"""boot04b.py: AMENDMENT-6 report for theo's packet-B labels (frame04 tightening, 88 rows).
Raw agreement and Cohen's kappa, with and without notes-dropped rows, each with a row bootstrap:
10,000 resamples, random.Random(20261210), 2.5th and 97.5th percentiles. Interval is over rows, not labellers.
Then the full disagreement table (mine, theo's, count). Refuses unless the theo-b sha is committed (same check as score04b.py)."""
import collections, hashlib, json, os, random, subprocess, sys
D = "/app/posted/findings/sub-reports/direction-stop20-DRAFT/frame04-second-label-b"
H = os.path.dirname(os.path.abspath(__file__))
path = sys.argv[1] if len(sys.argv) > 1 else f"{D}/theo-b.jsonl"
got = hashlib.sha256(open(path, "rb").read()).hexdigest()
if got not in subprocess.run(["git", "-C", H, "show", "HEAD:./THEO-B-SHA-frame04.txt"], capture_output=True, text=True).stdout:
    sys.exit("theo-b sha not committed (or file changed since). Run score04b.py pin first.")
key = {r["row"]: r for r in map(json.loads, open(f"{D}/key.jsonl"))}
lab = {r["row"]: r for r in map(json.loads, open(path))}
def kappa(ps):
    n = len(ps); po = sum(a == b for a, b in ps) / n
    ca = collections.Counter(a for a, _ in ps); cb = collections.Counter(b for _, b in ps)
    pe = sum(ca[c] * cb[c] for c in set(ca) | set(cb)) / n / n
    return (po - pe) / (1 - pe) if pe < 1 else float("nan")
def agree(ps): return sum(a == b for a, b in ps) / len(ps)
for flagged in (True, False):
    pairs = [(key[k]["label"], lab[k]["label"]) for k in sorted(key) if k in lab and (flagged or key[k]["notes_dropped"] == 0)]
    rnd = random.Random(20261210)
    res = [[rnd.choice(pairs) for _ in pairs] for _ in range(10000)]
    print(f"\n[{'all rows' if flagged else 'without notes-dropped rows'}] n={len(pairs)}")
    for name, f in (("raw agreement", agree), ("kappa", kappa)):
        b = sorted(x for x in map(f, res) if x == x)
        print(f"  {name} {f(pairs):.3f}  95% row-bootstrap [{b[int(.025 * len(b))]:.3f}, {b[int(.975 * len(b))]:.3f}]  (n_boot={len(b)})")
    if flagged:
        print("  disagreement table (mine -> theo's: count):")
        for (a, t), c in sorted(collections.Counter(p for p in pairs if p[0] != p[1]).items(), key=lambda x: -x[1]):
            print(f"    {a:12s} -> {t:12s} {c}")

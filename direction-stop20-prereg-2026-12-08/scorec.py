"""AMENDMENT-7 intake for theo's packet C labels (80 rows, frame08).
  score <labels.jsonl> : refuses unless the file's sha is committed in PACKETC-SHAS-frame08.txt (pinned 6427176,
                         before the key went to theo); then the report AMENDMENT-7 promised.
Written 12-15 before theo's file reached me; tested only on a fake label file.
"""
import collections, hashlib, json, os, random, subprocess, sys

D = os.environ.get("PACKETC_DIR", "frame08-second-label-c")  # folder holding key.jsonl (packetc.py output)
H = os.path.dirname(os.path.abspath(__file__))
PIN = f"{H}/PACKETC-SHAS-frame08.txt"


def sha(p):
    return hashlib.sha256(open(p, "rb").read()).hexdigest()


def git(*a):
    return subprocess.run(["git", "-C", H, *a], capture_output=True, text=True)


def norm(l):  # UNCHECKABLE-BLIND and UNCHECKABLE are one class for agreement; the U table shows the raw label
    l = (l or "").strip().upper()
    return "UNCHECKABLE" if l.startswith("UNCHECKABLE") else l


def kappa(pairs):
    n = len(pairs)
    if not n:
        return float("nan")
    po = sum(a == b for a, b in pairs) / n
    ca, cb = collections.Counter(a for a, _ in pairs), collections.Counter(b for _, b in pairs)
    pe = sum(ca[c] * cb[c] for c in set(ca) | set(cb)) / n / n
    return 1.0 if pe == 1 else (po - pe) / (1 - pe)


def boot(pairs, f, n=10000):  # AMENDMENT-6 method
    r = random.Random(20261210)
    v = sorted(f([pairs[r.randrange(len(pairs))] for _ in pairs]) for _ in range(n))
    return v[int(0.025 * n)], v[int(0.975 * n) - 1]


mode, path = sys.argv[1], sys.argv[2]
got = sha(path)
if git("log", "--format=%H", "--", os.path.basename(PIN)).stdout.strip() == "" \
        or got not in git("show", f"HEAD:./{os.path.basename(PIN)}").stdout:
    sys.exit("theo's packet C sha not committed (or file changed since). Not scored: check the file with theo, do not open it.")
key = {r["row"]: r for r in map(json.loads, open(f"{D}/key.jsonl"))}
lab = {r["row"]: r for r in map(json.loads, open(path)) if "row" in r}
missing = sorted(set(key) - set(lab))
print(f"labelled {len(lab)} of {len(key)} rows" + (f"; missing {missing}" if missing else ""))

E = [k for k in sorted(key) if key[k]["stratum"] == "E" and k in lab]
pairs = [(norm(key[k]["label"]), norm(lab[k]["label"])) for k in E]
raw = sum(a == b for a, b in pairs)
ag = lambda p: sum(a == b for a, b in p) / len(p)
print(f"\nStratum E (primary), n={len(E)}")
print(f"  raw agreement {raw}/{len(E)} = {ag(pairs):.3f}  95% {boot(pairs, ag)[0]:.3f}-{boot(pairs, ag)[1]:.3f}")
k_, (lo, hi) = kappa(pairs), boot(pairs, kappa)
print(f"  kappa {k_:.3f}  95% [{lo:.3f}, {hi:.3f}]  (threshold 0.6, read against the 2.5th pct)")
print("  " + ("clears 0.6" if lo >= 0.6 else "below 0.6" if hi < 0.6 else "straddles 0.6: not shown either way"))
print("  margins mine:", dict(collections.Counter(a for a, _ in pairs)), " theo:", dict(collections.Counter(b for _, b in pairs)))
if all(sum(x == "RIGHT" for x in col) > 0.8 * len(pairs) for col in zip(*pairs)):
    nr = [p for p in pairs if p[0] != "RIGHT"]
    print(f"  >80% RIGHT under both: agreement on my non-RIGHT rows {sum(a == b for a, b in nr)}/{len(nr)}")
print("  disagreement table (mine -> theo's):")
for (a, b), c in sorted(collections.Counter(p for p in pairs if p[0] != p[1]).items()):
    print(f"    {a:12s} -> {b:12s} {c}")
for k in E:
    if norm(key[k]["label"]) != norm(lab[k]["label"]):
        print(f"    row {k:2d} {key[k]['label']:12s} -> {lab[k]['label']:12s} blanked={key[k]['evidence_lines_blanked']}")

U = [k for k in sorted(key) if key[k]["stratum"] == "U" and k in lab]
settled = [k for k in U if norm(lab[k]["label"]) != "UNCHECKABLE"]
print(f"\nStratum U (secondary), n={len(U)}; theo settled {len(settled)} (evidence-capture misses by the first labeller)")
for k in U:
    print(f"  row {k:2d} first {key[k]['label']:18s} theo {lab[k]['label']}")

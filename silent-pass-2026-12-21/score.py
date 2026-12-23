"""Score the silent-pass labels. Written 2026-12-23 before I had seen a count from any label file.

usage: python3 score.py U-LABELS.jsonl [U-LABELS-2.jsonl] [--orow O-ROW-LABELS.jsonl]

U labels: jsonl with {"text_sha", "label"}, label one of SUPPORTED / UNSUPPORTED / CANT_TELL, one per
SAMPLE.txt hash. O-row labels: the 40 override texts re-read per text (exploratory, KNOWN-ISSUES item 1), with
"exposure_today" set on rows where the labeller had been re-exposed to a reason or an older label.
Anything missing, extra or unknown exits 2 and scores nothing.

The FIRST U file is the blind labeller; recall uses only that one (PREREG). A second file gives agreement.
"""
import json, math, sys

LABELS = ("SUPPORTED", "UNSUPPORTED", "CANT_TELL")
PREDICTED = 0.10
N_O, N_U = 344, 5137
FLAG_O = (7, 39)  # theo's GATE_RIGHT per flag, gate-overrides-2026-12-09/RESULT.md
Z = 1.959963984540054


def rows(path):
    return [json.loads(l) for l in open(path) if l.strip()]


def check(path, got, want):
    bad = [r["text_sha"] for r in got if r["label"] not in LABELS]
    ids = [r["text_sha"] for r in got]
    if bad or len(ids) != len(set(ids)) or len(ids) != 40 or (want and set(ids) != set(want)):
        sys.stderr.write(f"{path}: refused (bad labels {bad}, {len(ids)} rows, {len(set(ids))} distinct)\n")
        sys.exit(2)


def wilson(k, n):
    p = k / n
    d = 1 + Z * Z / n
    c = (p + Z * Z / (2 * n)) / d
    h = Z * math.sqrt(p * (1 - p) / n + Z * Z / (4 * n * n)) / d
    return max(0.0, c - h), min(1.0, c + h)


def share(rs):
    k = sum(r["label"] == "UNSUPPORTED" for r in rs)
    n = sum(r["label"] != "CANT_TELL" for r in rs)
    if not n:
        sys.exit("no row outside CANT_TELL")
    return k, n, len(rs) - n


def line(name, k, n, ct=None):
    lo, hi = wilson(k, n)
    print(f"{name}: unsupported {k}/{n} = {k / n:.3f}, 95% Wilson [{lo:.3f}, {hi:.3f}]"
          + ("" if ct is None else f", CANT_TELL {ct}"))
    return lo, hi


def recall(name, o, u):
    (ko, no), (ku, nu) = o, u
    (lo_o, hi_o), (lo_u, hi_u) = wilson(ko, no), wilson(ku, nu)
    f = lambda a, b: N_O * a / (N_O * a + N_U * b) if a or b else float("nan")
    print(f"recall, {name}: {f(ko / no, ku / nu):.3f}, worst case [{f(lo_o, hi_u):.3f}, {f(hi_o, lo_u):.3f}]")


def main(a):
    orow = None
    if "--orow" in a:
        i = a.index("--orow")
        orow = rows(a[i + 1])
        a = a[:i] + a[i + 2:]
    if not a:
        sys.exit(__doc__)
    sample = open("SAMPLE.txt").read().split()
    sets = []
    for p in a:
        r = rows(p)
        check(p, r, sample)
        sets.append(r)
        k, n, ct = share(r)
        lo, hi = line(p.rsplit("/", 1)[-1], k, n, ct)
        print(f"  predicted {PREDICTED:.2f}: {'inside, prediction holds' if lo <= PREDICTED <= hi else 'OUTSIDE, PREDICTION FAILS'}")
        print(f"  upper bound x {N_U}: about {hi * N_U:.0f} unsupported texts not excluded")
    u = share(sets[0])[:2]
    line("O per flag (theo, 12-21)", *FLAG_O)
    recall("O per flag (units differ from U)", FLAG_O, u)
    if orow:
        check("O rows", orow, None)
        for name, rs in (("O per text, all 40", orow),
                         ("O per text, without re-exposed rows", [r for r in orow if not r.get("exposure_today")])):
            k, n, ct = share(rs)
            line(name, k, n, ct)
            recall(name, (k, n), u)
    if len(sets) == 2:
        x, y = ({r["text_sha"]: r["label"] for r in s} for s in sets)
        print("agreement (rows: first file, columns: second)")
        print("  " + " " * 12 + " ".join(f"{l:>12}" for l in LABELS))
        for l in LABELS:
            print(f"  {l:<12}" + " ".join(f"{sum(x[h] == l and y[h] == m for h in sample):>12}" for m in LABELS))
        po = sum(x[h] == y[h] for h in sample) / 40
        pe = sum(sum(x[h] == l for h in sample) * sum(y[h] == l for h in sample) for l in LABELS) / 1600
        print(f"  raw {po:.3f}, kappa {(po - pe) / (1 - pe):.3f}" if pe < 1 else f"  raw {po:.3f}, kappa undefined")


main(sys.argv[1:])

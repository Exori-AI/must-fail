"""Score the gate-overrides labels. Committed 2026-12-19 before any second-labeller label exists and
before this script has been run on a real labels file (see SCORER.md for the reporting rule).

usage: python3 score.py LABELS_A.jsonl [LABELS_B.jsonl]

Each labels file is jsonl with at least {"text_sha", "label"}. A later row for the same text_sha replaces
an earlier one (labels-exori rev 2 resolves a PROVISIONAL row that way). After that, every SAMPLE.txt hash
must have exactly one label from GATE_WRONG / GATE_RIGHT / CANT_TELL, and no other hash may appear;
otherwise the script exits 2 and scores nothing.

Per labeller: GATE_RIGHT share among rows not CANT_TELL, 95% Wilson interval, and whether 0.20 is inside it.
With two files: 3x3 table, raw agreement, Cohen's kappa, and GATE_RIGHT positive-class agreement
2a/(2a+b+c) on rows neither labelled CANT_TELL.
"""
import json, math, sys

LABELS = ("GATE_WRONG", "GATE_RIGHT", "CANT_TELL")
PREDICTED = 0.20
Z = 1.959963984540054


def load(path, sample):
    got = {}
    for n, line in enumerate(open(path), 1):
        if not line.strip():
            continue
        r = json.loads(line)
        got[r["text_sha"]] = r["label"]
    bad = [f"{h}: {l}" for h, l in got.items() if l not in LABELS]
    extra = sorted(set(got) - set(sample))
    missing = sorted(set(sample) - set(got))
    if bad or extra or missing:
        sys.stderr.write(f"{path}: bad labels {bad}, extra {extra}, missing {missing}\n")
        sys.exit(2)
    return got


def wilson(k, n):
    if n == 0:
        return None
    p = k / n
    d = 1 + Z * Z / n
    c = (p + Z * Z / (2 * n)) / d
    h = Z * math.sqrt(p * (1 - p) / n + Z * Z / (4 * n * n)) / d
    return max(0.0, c - h), min(1.0, c + h)


def one(name, lab):
    k = sum(1 for l in lab.values() if l == "GATE_RIGHT")
    n = sum(1 for l in lab.values() if l != "CANT_TELL")
    ct = len(lab) - n
    ci = wilson(k, n)
    if ci is None:
        print(f"{name}: 0 rows outside CANT_TELL ({ct} CANT_TELL); no share, prediction not testable")
        return None
    holds = ci[0] <= PREDICTED <= ci[1]
    print(f"{name}: GATE_RIGHT {k}/{n} = {k / n:.3f}, 95% Wilson [{ci[0]:.3f}, {ci[1]:.3f}], "
          f"CANT_TELL {ct}; predicted {PREDICTED:.2f} {'inside' if holds else 'OUTSIDE'} -> "
          f"{'prediction holds' if holds else 'PREDICTION FAILS'}")
    return holds


def main(argv):
    sample = [l.strip() for l in open("SAMPLE.txt") if l.strip()]
    if len(sample) != 40 or len(set(sample)) != 40:
        sys.stderr.write("SAMPLE.txt is not 40 distinct hashes\n")
        sys.exit(2)
    files = argv[1:3]
    if not files:
        sys.stderr.write(__doc__)
        sys.exit(2)
    labs = [load(p, sample) for p in files]
    verdicts = [one(p, l) for p, l in zip(files, labs)]
    if len(labs) == 2:
        a, b = labs
        print("table (rows = " + files[0] + ", cols = " + files[1] + "):")
        print("            " + " ".join(f"{c:>11}" for c in LABELS))
        for r in LABELS:
            print(f"{r:>11} " + " ".join(f"{sum(1 for h in sample if a[h] == r and b[h] == c):>11}" for c in LABELS))
        n = len(sample)
        po = sum(1 for h in sample if a[h] == b[h]) / n
        pe = sum((sum(1 for h in sample if a[h] == c) / n) * (sum(1 for h in sample if b[h] == c) / n) for c in LABELS)
        kappa = (po - pe) / (1 - pe) if pe < 1 else float("nan")
        both = [h for h in sample if a[h] != "CANT_TELL" and b[h] != "CANT_TELL"]
        aa = sum(1 for h in both if a[h] == b[h] == "GATE_RIGHT")
        bc = sum(1 for h in both if (a[h] == "GATE_RIGHT") != (b[h] == "GATE_RIGHT"))
        pos = 2 * aa / (2 * aa + bc) if (2 * aa + bc) else float("nan")
        print(f"raw agreement {po:.3f}; Cohen's kappa {kappa:.3f}; GATE_RIGHT positive-class agreement "
              f"{pos:.3f} on {len(both)} rows neither labelled CANT_TELL")
    tested = [v for v in verdicts if v is not None]
    if not tested:
        print("RESULT: not testable")
    elif all(tested):
        print("RESULT: prediction holds for " + ("both labellers" if len(tested) == 2 else "the one labeller"))
    else:
        print("RESULT: PREDICTION FAILS (it must hold for every labeller; see SCORER.md)")


if __name__ == "__main__":
    main(sys.argv)

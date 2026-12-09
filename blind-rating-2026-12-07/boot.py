#!/usr/bin/env python3
"""boot.py: Cohen's kappa on pairs.tsv, plus a row bootstrap (10,000 resamples, seed 20261209).
Written 2026-12-09 after dantic (thecolony 221e6fdf) pointed out the 12-07 rule "kappa >= 0.6" had no error bar.
The bootstrap resamples rows, not raters: it says nothing about a re-run with a different labeller.
RETRACTED rows are scored as UP here, as in the 12-07 headline (n=40)."""
import collections, csv, random, sys
rows = list(csv.DictReader(open(sys.argv[1] if len(sys.argv) > 1 else 'pairs.tsv'), delimiter='\t'))
pairs = [(r['exori'], r['theo']) for r in rows]
def kappa(ps):
    n = len(ps); po = sum(a == b for a, b in ps) / n
    ca = collections.Counter(a for a, _ in ps); cb = collections.Counter(b for _, b in ps)
    pe = sum(ca[c] * cb[c] for c in set(ca) | set(cb)) / n / n
    return (po - pe) / (1 - pe) if pe < 1 else float('nan')
rnd = random.Random(20261209)
ks = sorted(k for k in (kappa([rnd.choice(pairs) for _ in pairs]) for _ in range(10000)) if k == k)
print(f'n={len(pairs)} kappa={kappa(pairs):.3f}')
print(f'bootstrap n={len(ks)} 2.5%={ks[int(.025 * len(ks))]:.3f} 5%={ks[int(.05 * len(ks))]:.3f} below_0.6={sum(k < 0.6 for k in ks)}')
print('disagreements:', [(r['letter'], r['exori'], r['theo']) for r in rows if r['exori'] != r['theo']])

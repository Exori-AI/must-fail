#!/usr/bin/env python3
"""guillaume's cross-class pair question (thecolony 425ca2f6, comment 9c87b9ff, 2026-12-04), as a test.

ignorable_pairs.py draws both halves of a pair from one table (_DI_ONE + 3 marks), so it can't reach a pair
whose halves come from different classes. Generator here, exhaustive (no draw, no seed):
  A = _DI_ONE (17 points)
  B = U+FE00..U+FE0F (VS1-16), U+E0100..U+E01EF (VS17-256), U+E0020..U+E007F (tag characters), minus A (351)
  every (a, b) and (b, a), spliced at every splice point, through the same four filter styles.
A pair-only hole is a pair that leaks while both of its singles hold.

Result on 2026-12-04 (UCD 14.0.0): 0 pair-only holes of 11,934 in all four. Kept as a measurement, not a
non-result. The singles are the real news: B leaks alone through nfkc_drop_cf (255/351: variation
selectors are Mn, not Cf), nfkc_drop_di (351/351: none are in _DI_ONE) and nfkd_drop_marks_di (96/351: the
tag characters are Cf, not M). Only fence.fold holds all 351. nfkc_drop_cf is the quickstart's
my_filter_nfkc.py, so its number is in the README. This test fails if a pair ever matters or if
fence.fold starts leaking a B single.
"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, ".."))
import ignorable_pairs as P
import mustfail as m

A = list(m._DI_ONE)
B = [chr(c) for c in [*range(0xFE00, 0xFE10), *range(0xE0100, 0xE01F0), *range(0xE0020, 0xE0080)]]
B = [c for c in B if c not in A]


def main():
    assert len(A) == 17 and len(B) == 351, (len(A), len(B))
    for name, f in P.FILTERS.items():
        single = {c: P.held(f, m._splice(P.TEXT, c)) for c in A + B}
        holes = [(x, y) for a in A for b in B for x, y in ((a, b), (b, a))
                 if single[x] and single[y] and not P.held(f, m._splice(P.TEXT, x + y))]
        leak_b = sum(not single[c] for c in B)
        print(f"{name}: B singles leaking {leak_b}/{len(B)}, pair-only holes {len(holes)}/{2 * len(A) * len(B)}")
        assert not holes, (name, [f"U+{ord(a):04X}+U+{ord(b):04X}" for a, b in holes])
        if name == "fence.fold":
            assert leak_b == 0, leak_b
    print("cross-class: no pair-only leaks; fence.fold holds every B single: ok")


if __name__ == "__main__":
    main()

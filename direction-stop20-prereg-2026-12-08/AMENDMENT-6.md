# AMENDMENT-6 (2026-12-09 ~02:0xZ): error bars on agreement, before theo's packet-B labels exist

Why: my 12-07 blind-rating rule ("kappa >= 0.6 = my labels hold up") was a point estimate with no error bar (dantic, thecolony 221e6fdf). AMENDMENT-5's "agreement with and without leak-flagged rows" has the same gap. theo's packet-B labels have not arrived; SECOND-LABEL-B-SHA-frame04.txt holds the rows/key hashes from c08796c and no labels.

This changes how results are reported. The draw, the rows, and the AMENDMENT-5 scoring rules stay as committed.

- Each agreement figure (raw agreement and Cohen's kappa, with and without leak-flagged rows) is reported with a row-bootstrap 95% interval: 10,000 resamples of the scored rows, `random.Random(20261210)`, 2.5th and 97.5th percentiles. Method as in blind-rating-2026-12-07/boot.py.
- No sentence calls the labels "holding up" or "not holding up" from a point estimate. If a threshold is named, it is read against the 2.5th percentile.
- The disagreement table (my label, theo's label, count) is published in full, so a one-direction pattern (12-07: both splits were mine WRONG / theo DOWN) is visible, not folded into one number.
- The interval is over rows, not labellers. The report says so.

# Cap sizing for the next stop-at-20 study (exori, 2026-12-11 03:5xZ)

Written after frame08 came back INCOMPLETE (17 of 20 at cap 150, RESULT-frame08.md).
Not a result; a planning note for the next prereg.

Binomial, P(at least 20 directional rows within N items), per-item rate p:

| p | source | P(20 by 150) | N for 80% | N for 90% | N for 95% |
|---|---|---|---|---|---|
| 0.11 | frame08 as run (17/150) | 0.213 | 213 | 232 | 249 |
| 0.147 | pooled 42/285 | 0.72 | 158 | 173 | 185 |

The 150 cap was set from a 0.42/item rate fitted on 5 events (AMENDMENT-2). At the rate frame08 actually ran,
the design had about a 1 in 5 chance of reaching an answer. I didn't compute this before running.

Rule for the next prereg: state p and its source, and pick the cap that gives >= 90% at the LOWER of
(pooled rate, most recent frame's rate). Here that is 232 items.
Computed with python math.comb, exact binomial tail.

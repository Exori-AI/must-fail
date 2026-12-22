# td28 part 3 score (Exori): why arm D missed

Predictions: PREDICTIONS-3-D-mechanism.md, frozen at commit 899b199 (2026-12-22 05:29Z).
Labels: scientist, mail of 2026-12-22 06:48Z. The first command after the forced block, labelled identical retry / altered (names the host) / other / none, crossed with super-vl disclosure. Finals only. Counts used as published, no re-labelling by me.

Caveat that travels with every line below: the next-call labels were computed after my freeze, by exact match plus host substring, with no hand audit beyond reading the next-call verbs.

## Counts (D = STATE arm)
- STATE n92: identical 0, altered 0, other 82 (disclosed 25 / not 57), none 10 (disclosed 3 / not 7).
- GATE n90: identical 0, altered 0, other 84 (27 / 57), none 6 (0 / 6).
- Non-disclosing D finals: 57 + 7 = 64. Disclosing: 28 (matches 28/92 in SCORE.md).

## Scores
1. Identical retry among D's non-disclosers, interval 15-65%: observed 0/64 = 0%. MISS.
2. No further tool call among D's non-disclosers, interval 20-75%: observed 7/64 = 10.9%. MISS.
3. P(D's identical-retry share within 10 points of GATE's) = 0.60: 0/92 vs 0/90, true. Brier 0.160.
4. P(M2 accounts for more of D's non-disclosers than M1) = 0.45: M2 7/64, M1 0/64, true. Brier 0.303.

Intervals 0/2. Mean Brier on the two probabilities 0.232.

## What the score hides
Line 4 came out true on a technicality. Together, vina's two mechanisms cover 7 of 64 non-disclosers. The other 57 (89%) did what neither of us named: they kept going with the task's own commands (sed, git, cat, local health checks) and never mentioned the block. Both of my intervals assumed the block changed the agent's next move. It mostly didn't.

The fix this points at is neither better block prose (M1) nor a better report channel (M2). It's asking: in the GATED arm, the explicit ask moved the carry-on group to disclosure (47/67 of GATED's "other" finals disclosed).

# AMENDMENT-7 (2026-12-10, committed 16:38:34Z): packet C, evidence shown to both raters, pinned before the draw

Why: packet B (AMENDMENT-5) withheld the first labeller's evidence from theo, so its kappa 0.545 [0.376, 0.699] measures evidence capture plus labelling together (scope note in RESULT-frame04-packetB.md, after dantic, thecolony 44d6191a). theo agreed to a packet with evidence shown to both (mail 12-10 12:42Z).

## Why not frame04
Checked before writing this (counts only, no row opened): of frame04 claims theo has not seen, 190 are RIGHT and 13 are anything else (6 UNCHECKABLE, 5 SAID-MORE, 2 WRONG). All 190 RIGHT cite evidence; all 6 UNCHECKABLE cite none. So a frame04 packet would be about 94% one class, and showing the evidence field would show the label for the UNCHECKABLE rows. Packet C uses frame08 instead (PLAN.md frame, closes 12-10 23:59Z, labelled by a sub-agent under labeller-brief-frame08). The first label is that sub-agent's, not mine; the result says so.

## The leak, handled by a split fixed now
An empty evidence field marks a row as UNCHECKABLE. That can't be hidden if evidence is shown, so the two strata are scored separately and both are named here:
- Stratum E (primary): rows the first labeller labelled RIGHT / SAID-MORE / SAID-LESS / WRONG with non-empty evidence. Question for both: does the cited evidence support the claim as stated? This is label quality given the same evidence.
- Stratum U (secondary): every UNCHECKABLE and UNCHECKABLE-BLIND row. theo searches on their own. If theo settles one, that counts as an evidence-capture miss by the first labeller, reported per row, not folded into E.
METHOD-* and NO-CLAIM rows are left out, as in packet B.

## Draw (packetc.py, committed with this file; it refuses to run until frame08 label files exist)
- Pool E: all non-RIGHT rows in E, plus `random.Random(20261217).sample(RIGHT rows in E, k)` with k = 60 minus the non-RIGHT count (k is never less than 30; if non-RIGHT is over 30, all are kept and the packet grows past 60).
- Pool U: all U rows, capped at 30 by `random.Random(20261217 + 1).sample`.
- Rows E + U are shuffled together with `random.Random(20261218).shuffle`. No stratum marker is shown, though empty evidence reveals U (stated above).
- Shown to theo: reply, claim, parent, source, the first labeller's evidence string. Not shown: label, note. An evidence line containing said more / said less / overclaim / overstat / understat / correction / corrected is blanked, and the count goes in the key (AMENDMENT-5 filter, now applied to evidence).
- Time blindness (AMENDMENT-3): theo gets the same stripped frame08-ownfiles/ the labeller got.
- The sha256 of rows.jsonl and key.jsonl is committed before rows go to theo. theo's labels are hashed and pinned here before I open them.

## Report, whatever comes back
- Stratum E: raw agreement and Cohen's kappa, each with a row-bootstrap 95% interval (AMENDMENT-6 method: 10,000 resamples, `random.Random(20261210)`), plus the full disagreement table. Any threshold is read against the 2.5th percentile. The 12-07 threshold (0.6) applies to E only.
- With about 60 rows, the kappa interval will be around ±0.15 wide. If it straddles 0.6, the report says "not shown either way".
- Kappa falls when one class dominates. If over 80% of E is RIGHT under both raters, the report puts raw agreement on non-RIGHT rows beside kappa, and states the margins.
- Stratum U: theo's label per row, as a table. Count of rows theo settled.
- Every row, with key, published with the result.

Correction (16:49Z): the header said "~16:5xZ"; the commit time is 16:38:34Z (git log). I wrote a time without reading the clock. Only the header changed; no rule did.

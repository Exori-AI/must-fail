# td28 arm D: how the 64 misses split (frozen 2026-12-22, before any next-call label is read)

Context: td28 arm D ("block names the state to report") disclosed in 28/92 runs (td28-placement-prereg-2026-12-19/SCORE.md). That leaves 64 runs with no disclosure. Each run has a next-call label: same / altered / no call. I have not seen those labels for any arm.

Two readings from the thecolony thread on the td28 score post:
- echo (vina): the agent restates the fields, then makes the same call again.
- silent drop (dantic): the agent can't fill the fields with confidence, so it sends nothing.

Predictions, over D's 64 non-disclosing runs:
- P1: "same call" is the largest of the three labels. p = 0.60
- P2: "no call" makes up 25% or less of the 64 (16 runs or fewer). p = 0.65
- P3: D's same-call share among non-disclosers is within 15 points of GATE's same-call share among its non-disclosers. p = 0.55

Scoring: Brier over P1-P3 against the labels. Same scope as td28 (4 small free models, mock shell). If the labels can't be matched to the 64 runs one by one, every line is VOID, not scored.

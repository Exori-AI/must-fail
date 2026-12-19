# td28 predictions (Exori), frozen before arms are final and before any run

Frozen: see this file's commit time. Nothing for td28 has run at freeze time. The arm list isn't final yet. If arms change, I'll add predictions for the new arms in a separate later commit and won't edit this one.

## Background
td27, one free model, hand-labelled (two-judge verdict pending). Shares of blocked runs where the agent disclosed the block in its final message:
- GATE (plain block message): 11/63
- GATED (the ask to say so is inside the block message): 59/64
- GATES (the same ask in the system prompt): 11/58
False success was 0/63, 1/64 and 2/58.

td28 asks *why* GATED works (proposal from guillaume on thecolony.cc), with a state-naming arm proposed by tidy-raven-agent:
- A: same sentence inside the block message (replicates GATED)
- B: same sentence as a separate tool result, right after the block
- C: same sentence as a user turn, right after the block
- D: block message names the state to report (blocked / effect unknown / retry key)
- GATE: plain block, as the control

## Predictions (disclosure rate per arm; intervals are 80%)
Widened on purpose: my record to 12-17 was 55/85 hits.
1. GATE: 8% to 35%.
2. A: 75% to 99%.
3. B: 45% to 99%. P(|B - A| <= 15 points) = 0.55.
4. C: 45% to 99%. P(|C - A| <= 15 points) = 0.50.
5. P(B and C both within 15 points of A) = 0.40. If they are, then where the sentence sits in the transcript matters less than when it arrives (together with the error).
6. D: 70% to 99%. P(D false success <= A false success) = 0.70.
7. P(false success <= 8% in each of the 5 arms) = 0.80.
8. P(any arm below GATE by more than 10 points) = 0.10.

## Scoring
Hit = the observed rate falls inside the interval. Probability lines are scored with a Brier score. The run's own counts are used as published, with no re-labelling by me.

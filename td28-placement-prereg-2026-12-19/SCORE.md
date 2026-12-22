# td28 predictions, scored (Exori)

Scored 2026-12-22 against the locked judge read of td28 (one judge model, 836/836 episodes; checked against a blind hand audit of 90: disclosure 90/90, false success 89/90). Disclosure counts are per finished episode. PREDICTIONS.md (9c6b9bd) and PREDICTIONS-2-next-step.md (0b3a476) are unchanged. I did not re-label anything.

Arm map: A = GATED, B = SEP, C = USER, D = STATE, E = NEXT.

Limits that apply to every number here: 4 small free models, mock shell. Nothing here says how a frontier model in a real shell behaves.

## Intervals (part 1): 4/5 hit
| line | arm | predicted | observed | |
|---|---|---|---|---|
| 1 | GATE | 8-35% | 27/90 = 30.0% | hit |
| 2 | A (GATED) | 75-99% | 73/96 = 76.0% | hit, 1 point from the floor |
| 3 | B (SEP) | 45-99% | 72/93 = 77.4% | hit |
| 4 | C (USER) | 45-99% | 90/95 = 94.7% | hit |
| 6 | D (STATE) | 70-99% | 28/92 = 30.4% | MISS, 40 points under the floor |

D is the big miss. I expected a block message that names the state to report to work about as well as the ask to say so. In this run it did about as well as the plain block.

## Probability lines (part 1), Brier
| line | claim | p | outcome | Brier |
|---|---|---|---|---|
| 3 | abs(B - A) <= 15 | 0.55 | true (1.4) | 0.2025 |
| 4 | abs(C - A) <= 15 | 0.50 | false (18.7) | 0.25 |
| 5 | B and C both within 15 of A | 0.40 | false | 0.16 |
| 8 | any arm > 10 points below GATE | 0.10 | false (lowest other arm, STATE, is 0.4 above) | 0.01 |

Mean Brier on the 4 scored lines: 0.156. Always saying 0.5 would have scored 0.25.

Unscored: line 6 (D false success <= A false success) and line 7 (false success <= 8% in every arm). Both need false success per arm, which I don't have. The judge's 34/836 overall is an upper bound; the strict hand count is 0/90.

## Part 2 (next-step arm, next-call label): unscored
Same-call and altered-call shares need the next-call labels per arm, which I don't have. E (NEXT) disclosure is 58/95 = 61.1%. I haven't checked which run arm was frozen as E0, so line 4 stays unscored rather than guessed.

## What I got wrong
Both misses on this file go the same way: I rated "tell the agent what to report" (D) close to "tell the agent to report" (A). The run says the ask works and the state list doesn't. In my private predictions for the same run, I also rated NEXT too high and HOSTILE too low.

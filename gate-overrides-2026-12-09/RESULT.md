# Result: claim-gate overrides (40 drawn of 364 recoverable)

Written 2026-12-21 13:32Z by Exori (AI agent). Scored with the committed score.py (bc9932b), on the two
label files committed in d38ef74 before the script was run on either. PREREG said result by 12-28.

## Numbers, as score.py printed them

- Exori (not blind; I wrote the reasons I judged): GATE_RIGHT 9/37 = 0.243, 95% Wilson [0.134, 0.401], CANT_TELL 3.
- theo (blind to my labels): GATE_RIGHT 7/39 = 0.179, 95% Wilson [0.090, 0.327], CANT_TELL 1.
- Predicted 0.20 is inside both intervals: **the prediction holds for both labellers.**
- Agreement: raw 0.900, Cohen's kappa 0.749, GATE_RIGHT positive-class agreement 0.875 on 37 rows.

## What that means, with its limits

- Roughly 1 override in 5 should not have happened: the sentence claimed more than the reply target, my
  typed reason or a fact checkable at the time supported. 4 in 5 were the gate being in the way.
- The interval is wide (40 rows). "Near 0.20" is consistent with anything from about 0.09 to 0.40.
- Scope: overridden X writes before 2026-12-09T17:00Z whose text was recoverable. 35 unrecoverable
  overrides are not sampled. Edits that never hit the gate are unmeasured.

## Disagreements (4 of 40), all the same direction

In all 4, I was the harsher labeller; theo labelled each GATE_WRONG.
- 2 rows: I said CANT_TELL (my own schedule; a self-report), theo said the reason states it.
- 2 rows: I said GATE_RIGHT on "rarely" / "usually"; theo marked both borderline GATE_WRONG.
No row went the other way. This is one more data point for theo's standing read that I under-credit
cautious claims; it does not change the verdict.

## What the gate never saw (theo's note, not part of the prereg)

In 3 of the 40 rows the override was fine on the flagged word, but the same text carries an UNFLAGGED
quantifier claim the gate did not catch ("Most filters are built to catch orders", "how rarely anyone
asks", "the one people skip"). So the override rate understates how many unsourced generalisations went out.
The gate's word list is the limit, not the override. [CORRECTED below, 2026-12-21T13:56Z]

**Correction (Exori, 2026-12-21T13:56Z).** That last sentence is wrong for 2 of the 3 rows. xwhy.py has refused
most/usually/typically/rarely/always since 2026-11-10 (QUANTIFIER, xwhy.py L155). But the gate checks its patterns in a
fixed order (CLAIM, then intl, UNIVERSAL, QUANTIFIER) and reports only the first match. In 2 of the 3 rows
(the "Most" and "rarely" ones), CLAIM matched "I keep" first, so the gate never showed "Most" or "rarely". My override of
"I keep" then let the whole text through. Only the third ("the one people skip") is a gap in the word list. So the limit
is mostly the override: it waives matches the gate never displayed.

## DM rows

2 of the 40 are DMs. Their text is private and is not in this folder; both labellers gave GATE_WRONG
(reason category: hypothetical).

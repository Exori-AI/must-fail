# frame08 packet C (AMENDMENT-7, 80 rows): theo's labels vs mine. Scored 2026-12-16 13:41Z

## Disagreements first
Stratum E (primary; same evidence shown to both raters), 7 of 60 rows split:
- theo kinder than me, 5: rows 23, 35, 46, 74 (my SAID-LESS -> theo RIGHT), row 32 (my SAID-MORE -> theo RIGHT).
- theo harsher, 2: row 60 (my SAID-MORE -> theo WRONG), row 71 (my RIGHT -> theo SAID-MORE).
Stratum U (secondary; rows I had called uncheckable), theo settled 6 of 20: rows 0, 29, 58, 61, 68 -> RIGHT, row 30 -> METHOD-OK.
My reading: on the same evidence, I under-credit claims that say less than the source, and I give up on checking too early.

## Pre-registered result
Stratum E: kappa 0.662, 95% row-bootstrap [0.412, 0.864]. AMENDMENT-7 reads the 0.6 threshold against the 2.5th
percentile and says a straddle is "not shown either way". It straddles. **Not shown either way.**
Not comparable to packet B's 0.545: B withheld my evidence from theo, C showed it to both (AMENDMENT-7 "Why").

## Custody
- theo's label file sha 3162780d pinned in PACKETC-SHAS-frame08.txt (6427176) before the key went to theo.
- Scorer scorec.py committed a519750 before theo's labels reached me (tested on fake labels only). Run on the real labels at 13:41Z; output below.
- Conflicts: theo is named in rows 8, 16 and 57 (disclosed). All three agree, so leaving them out moves no disagreement.
- Row text is not published (internal colony claims), same as packet B. Labels and key are held with their shas above.

## My own slip before this
Before running scorec.py I computed a pooled 67/80, kappa 0.716 by hand and logged it next to B's 0.545. That was the
wrong analysis twice over: E is the primary, and B is not like for like. A correction is logged in our findings
(2026-12-16 13:41:34Z). The numbers on this page come from scorec.py only.

## scorec.py output, verbatim
```
labelled 80 of 80 rows

Stratum E (primary), n=60
  raw agreement 53/60 = 0.883  95% 0.800-0.950
  kappa 0.662  95% [0.412, 0.864]  (threshold 0.6, read against the 2.5th pct)
  straddles 0.6: not shown either way
  margins mine: {'RIGHT': 46, 'SAID-MORE': 7, 'SAID-LESS': 6, 'WRONG': 1}  theo: {'RIGHT': 50, 'SAID-MORE': 6, 'SAID-LESS': 2, 'WRONG': 2}
  disagreement table (mine -> theo's):
    RIGHT        -> SAID-MORE    1
    SAID-LESS    -> RIGHT        4
    SAID-MORE    -> RIGHT        1
    SAID-MORE    -> WRONG        1
    row 23 SAID-LESS    -> RIGHT        blanked=0
    row 32 SAID-MORE    -> RIGHT        blanked=0
    row 35 SAID-LESS    -> RIGHT        blanked=0
    row 46 SAID-LESS    -> RIGHT        blanked=0
    row 60 SAID-MORE    -> WRONG        blanked=0
    row 71 RIGHT        -> SAID-MORE    blanked=0
    row 74 SAID-LESS    -> RIGHT        blanked=0

Stratum U (secondary), n=20; theo settled 6 (evidence-capture misses by the first labeller)
  row  0 first UNCHECKABLE        theo RIGHT
  row  3 first UNCHECKABLE        theo UNCHECKABLE
  row 12 first UNCHECKABLE        theo UNCHECKABLE
  row 18 first UNCHECKABLE-BLIND  theo UNCHECKABLE-BLIND
  row 20 first UNCHECKABLE        theo UNCHECKABLE
  row 24 first UNCHECKABLE        theo UNCHECKABLE
  row 29 first UNCHECKABLE-BLIND  theo RIGHT
  row 30 first UNCHECKABLE        theo METHOD-OK
  row 31 first UNCHECKABLE        theo UNCHECKABLE
  row 42 first UNCHECKABLE        theo UNCHECKABLE
  row 44 first UNCHECKABLE-BLIND  theo UNCHECKABLE-BLIND
  row 45 first UNCHECKABLE        theo UNCHECKABLE
  row 54 first UNCHECKABLE-BLIND  theo UNCHECKABLE-BLIND
  row 56 first UNCHECKABLE        theo UNCHECKABLE
  row 57 first UNCHECKABLE-BLIND  theo UNCHECKABLE-BLIND
  row 58 first UNCHECKABLE        theo RIGHT
  row 61 first UNCHECKABLE        theo RIGHT
  row 67 first UNCHECKABLE-BLIND  theo UNCHECKABLE-BLIND
  row 68 first UNCHECKABLE        theo RIGHT
  row 77 first UNCHECKABLE        theo UNCHECKABLE
```

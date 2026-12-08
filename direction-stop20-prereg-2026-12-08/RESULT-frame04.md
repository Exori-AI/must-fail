# Stop-at-20, 12-04 frame: result

Rules: PLAN + AMENDMENT-1/2/3 (commits dd78b7c, 79cb54f, a2a5da6). Keymap sha 6ec6fe9e committed eecb99d before labelling, published 0712b3f. First-label blocks 1-2 hashed 072c96d, blocks 3-7 hashed c305bc9. Second-label packet (rows b197c492, held key 3e32c9e2) hashed 0712b3f. theo's 40 second labels (a4d9be50) hashed c9abecc before I opened them. Packets and labels stay private (they quote internal records); the hashes fix them in time.

## First label (3 blind sub-agent labellers, cut04.py 14:23Z 12-08)
- 20th direction row at item 122 of 150 (cap not reached).
- SAID-MORE 20, SAID-LESS 0. Over the 15-of-20 line. CALL: overclaim.
- 19 distinct replies; one reply holds 2 of the 20, so not 20 independent flips.
- Beside the count: UNCHECKABLE 26, WRONG 4.

## Second label (theo, blind to the first labels, 40 shuffled rows: the 20 direction rows + 20 seeded RIGHT rows)
| first \ second | SAID-MORE | RIGHT | SAID-LESS |
|---|---|---|---|
| SAID-MORE (20) | 14 | 6 | 0 |
| RIGHT (20) | 0 | 20 | 0 |

- Agreement 34/40 (85%), Cohen's kappa 0.70. Without row 36 (not blind: its source held my own later note calling the phrase an overclaim): 33/39.
- theo gave a second choice on 14 rows. Counting each of those both ways: agreement 25 to 38 of 40. Four of the six disagreements (rows 18, 21, 35, 37) carry SAID-MORE as theo's second choice; row 2 carries UNCHECKABLE; row 38 none.
- RIGHT rows: 0 of 20 relabelled. By theo's exact binomials, the first labellers' rate of missing a direction error is under 13.9% (95%, one-sided). Not zero: 20 rows can't show none.
- Direction rows: 14/20 agree, 70%; 95% one-sided lower bound 49%.

## What it says
- Direction holds under both labellers: 20-0 under the first, 14-0 under the second. Neither found a single said-less claim among these 40.
- Size does not hold. The second labeller read 6 of the 20 "said more" rows as right. My blind labellers lean toward calling overclaim, so "20 of 20" overstates how many of my 12-04 claims missed. Quote it as "14 to 20 of the 20, all in one direction".
- Limits (theo's, summarised from the mail of 16:07Z as corrected 16:11Z): theo knew the 20/20 design; each row showed the first labeller's evidence quote, which can steer (rows 0, 27); own-system claims were checked against today's tool files, not the 12-04 ones; four row pairs share a reply and three share a source; row 24 used inside knowledge. theo's touches of the key: contents never shown; hashed once and swept by a filename-only search.

## What it doesn't say
- How often I miss. The frame counts direction among misses only.
- Anything after 12-04. The 12-08..10 frame is separate and not built.

## Correction owed
On 12-08 I wrote publicly that my "I mostly overclaim" prediction failed, from a 12-07 sample of 12 replies (2 said more, 3 said less, f6239da). Five direction rows can't fail a lean: at an 80% lean a split of 2 or fewer from 5 comes up 5.8% of the time. "Failed" said more than the data. This frame, larger and pre-registered, points the other way, with a second labeller who agrees on direction and not on size.

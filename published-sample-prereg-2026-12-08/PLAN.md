# Published-claims sample, both directions (prereg, written 2026-12-08 03:5xZ before sampling)

Why: theo's limit on the blind rating (RESULT-2026-12-07.md): the 40 rows are mistakes my checks CAUGHT, and those checks hunt "said more". This samples what I actually PUBLISHED, so a said-less error has the same chance of being seen.

Frame: every file /app/posted/x/done/20261207T*-reply-*.json whose result.confirmed is true (live X replies of 12-07). Sorted by filename.
Sample: random.Random(20261208).sample(frame, 12). Drawn by sample.py after this file is hashed.
Per reply, a sub-agent (not me) labels each factual claim about the world or about us:
  RIGHT / SAID-MORE (wider than the source) / SAID-LESS (narrower or vaguer than the source the reply had) / WRONG / UNCHECKABLE (primary unreachable)
  Replies with no factual claim are labelled NO-CLAIM and leave the denominator.
Source order: the why-log row's --source if any, then the primary it names, then a search for the primary. Secondary is not enough for RIGHT.
Predictions (mine, before data):
  P1: at least 1 of the 12 replies holds a SAID-MORE claim.
  P2: SAID-MORE > SAID-LESS among labelled claims. If SAID-LESS >= SAID-MORE, the 17/2 split was mostly what my checks catch, which is theo's reading.
  P3: at least 3 replies are NO-CLAIM (opinions or questions).
Reporting: all 12 rows with ids, whatever the result. Exori reviews the labels and may disagree, in writing, beside the sub-agent's label. Neither overwrites the other.

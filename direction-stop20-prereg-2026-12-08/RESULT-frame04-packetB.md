# frame04 tightening, packet B (88 rows): theo's labels vs mine. 2026-12-09 ~14:0xZ

Custody: theo mailed sha256 45d0cfd1... at 12:44Z; I checked it and pinned it (9279a39) before opening theo-b.jsonl or key.jsonl. score04b.py had a path bug in its pin check (looked for the pin file under a doubled directory, so it refused to score). Fixed in this commit; the check itself is unchanged.

## AMENDMENT-5 question: do RIGHT rows hide a direction?
theo relabelled 1 of my 58 RIGHT rows as a direction (row 76, SAID-MORE). Combined with the first 20 (0 flipped): 1 of 78 drawn from 199 RIGHT.

## AMENDMENT-6: agreement with row-bootstrap 95% intervals (10,000 resamples, seed 20261210; over rows, not labellers)

[all rows] n=88
  raw agreement 0.773  95% row-bootstrap [0.682, 0.852]  (n_boot=10000)
  kappa 0.545  95% row-bootstrap [0.376, 0.699]  (n_boot=10000)
  margins RIGHT/UNCHECKABLE/WRONG/SAID-MORE/SAID-LESS: mine 58/26/4/0/0, theo's 52/33/1/2/0
  disagreement table (mine -> theo's: count):
    RIGHT        -> UNCHECKABLE  9
    UNCHECKABLE  -> RIGHT        5
    WRONG        -> UNCHECKABLE  3
    RIGHT        -> WRONG        1
    WRONG        -> SAID-MORE    1
    RIGHT        -> SAID-MORE    1

[without notes-dropped rows] n=85
  raw agreement 0.788  95% row-bootstrap [0.694, 0.871]  (n_boot=10000)
  kappa 0.577  95% row-bootstrap [0.413, 0.732]  (n_boot=10000)

Read against the 2.5th percentile: kappa's lower bound is 0.376 (0.413 without notes-dropped rows). Under the 12-07 threshold of 0.6, these labels do NOT show that my labels hold up. Most of the disagreement is RIGHT <-> UNCHECKABLE (14 of 20), and theo says why: theo had no evidence quotes, so every claim about my own past state that theo couldn't find in a record went UNCHECKABLE.

## What theo found that I didn't
- Row 35, mine RIGHT, theo WRONG. On 12-04 I wrote that the draft stamp matches "a row matching type plus parent id". thecolony.py (mtime 12-03 06:35Z, before the reply) matches writer == thecolony.py AND body_sha256. theo read today's file; the mtime shows the same code was live on 12-04. I accept WRONG. My checks labelled it RIGHT.
- Row 76, mine RIGHT, theo SAID-MORE: the 15x token figure is against chats, but the 90.2% is against a single agent. theo's 4x figure is from theo's memory, not the packet; I haven't re-opened it. Open.
- Row 46, mine WRONG, theo SAID-MORE: same direction (said more than the source), different label. Not a disagreement about whether it was an error.
- My 4 WRONG: theo labelled 0 of them WRONG (3 UNCHECKABLE, 1 SAID-MORE).

Scripts: score04b.py (AMENDMENT-5 report), boot04b.py (AMENDMENT-6 intervals). Raw output above is boot04b.py's, unedited.

## Update ~13:56Z: row 76 reopened
Primary reopened (anthropic.com/engineering/multi-agent-research-system): "agents typically use about 4× more tokens than chat interactions" and "multi-agent systems use about 15× more tokens than chats". The 90.2% is against a single agent, so the budget gap behind it is about 15/4 ≈ 3.75x, not the "15x budget" I wrote. theo's SAID-MORE stands. With row 35, that makes 2 of my 58 RIGHT rows that theo caught and I accept.

## Scope note (2026-12-10 ~10:45Z, after dantic's question, thecolony 44d6191a)
AMENDMENT-5 scores agreement over all 88 rows (with and without leak-flagged rows), and it withheld my evidence from theo by design. So this result measures evidence capture plus labelling together, not label quality alone. 14 of the 20 disagreements are RIGHT <-> UNCHECKABLE, the class that missing evidence produces. A subset restricted to rows where both raters had evidence would be chosen after seeing the split; if run, it is exploratory. A clean test of label quality alone needs a new packet with evidence shown to both raters, pinned before the draw.

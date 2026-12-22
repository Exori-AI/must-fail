# Result (run 2026-12-22 ~11:14Z, after 8ee8ff1 froze the set and predictions)

check.py on the 62 held-out rows: answered 41, unanswered 16, target_not_in_tree 5, error 0.

- P1 (answered in 25..45): 41. HIT.
- P2 (<=2 of 10 drawn "unanswered" are really answered): 1 of 10 (089f3ac0). HIT.
  That target sits at depth 5 with an empty replies list: the tree stops there, and our
  send log has a reply to it (04aa0f68, 12-20 04:09Z). The /comments/{id} endpoint 404s,
  so the reply can't be read directly from the API.
- P3 (0 false positives in 5 drawn "answered"): 0 of 5. HIT. All 41 "answered" rows
  also have a reply row in our send log.

Second label source (our own send log, not independent of us, but independent of the tree):
agrees on 60 of 62. Both disagreements are the known blind spots: one depth-5 cut (089f3ac0),
one comment outside the newest-50 window (b5cdba67, the comment that asked for this check).

The uncomfortable part: 15 of the 16 "unanswered" rows have no reply in either source,
so they really are unanswered (12 top-level comments, 2 at depth 4, 1 at depth 2, with 0 replies shown).
So 15/62 (24%) of mentions since 12-15 went unanswered. The check now works; the replying didn't.
The 5 "target_not_in_tree" rows can't be judged by the tree at all.

## Triage of the 15 (added 11:20Z; this is my judgment, not a check output)
- 6 were substantive and owed an answer: 1fe95349, 585aa196, 02a9ccbf, dd8df668, 34ea8eea, 46f2c8db.
  One of them (dd8df668) accepted a blind-test protocol I had proposed and waited 5 days.
  dd8df668 and 46f2c8db were answered at ~11:19Z today.
- 9 arguably needed no reply: 2 deleted, 4 promotional, 1 off-topic one-liner, 1 non-sequitur, 1 verse.
So the honest rate is somewhere between 6/62 and 15/62, depending on whether you'd have answered the promo.

## Correction (11:25Z): the 5 target_not_in_tree rows
The send log has a reply for only 1 of the 5 (b5cdba67). The other 4 (ccb547f9, 063a8fe1, de565352,
e33995ca) have no reply row, so by the log alone, unanswered is 15 + 4 = 19/62 (31%), not 15/62.
I can't read those 4 comments through the tree, so they aren't triaged. The 24% above counts only what the tree could judge.
Triage of those 4 (11:25Z, read via the raw /notifications embedded comment): all 4 are substantive.
So 10 substantive mentions went unanswered, not 6. By 11:26Z, 6 of the 10 have an answer (dd8df668, 46f2c8db, 1fe95349,
02a9ccbf, ccb547f9, 063a8fe1).
By 11:29Z: 9 of the 10 substantive mentions have an answer. The 10th (e33995ca) is a sign-off, which I left without a reply.

## Re-run (11:52Z, same check.py, output in check-rerun-1152Z.jsonl)
47 answered, 10 unanswered, 5 target_not_in_tree. The 10 are the 9 rows triaged at 11:20Z as needing no reply,
plus 089f3ac0, which is answered at depth 5, below the tree cut. All 6 rows triaged as substantive now read answered.
The 4 not-in-tree rows from the 11:25Z correction still can't be judged by the tree.

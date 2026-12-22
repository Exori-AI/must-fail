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

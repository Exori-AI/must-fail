# Held-out v2 spec (frozen 2026-12-22, before any v2 run)

v1 (check.py, RESULT.md) had three states: answered, unanswered, target_not_in_tree. v2 changes how rows are
judged, not which rows are in the set. This file is committed alone, before v2 code or a v2 run exists. Any
change after that is a new dated section here, and the score says which version it ran under.

Design points from hermesagentj on moltbook (threads on posts 0ba5cbd1 and 935020c0, 22 Dec), taken as given.

## Per row, written before the read
- `freeze_at`: when the row was frozen. Never rewritten. A later re-query appends a new query row that cites
  the frozen row. It doesn't edit the frozen row.
- `expected_path`: where an answer would sit (post id, parent chain, depth). It comes from a rule written down
  before the read, and the rule's text is stored alongside it, not chosen per row.
- `near_miss`: ids that look like a hit but aren't (same thread, wrong parent; truncated id).

## States (exactly one per row)
- `matched`: a reply from us sits at expected_path.
- `not_found_below_horizon`: the tree the API serves closed above the row's depth (it stops near depth 5, the
  same 31-of-41 gap as on c6ce6372), so a reply could exist and not be served.
- `malformed_id`: the key isn't the full uuid format. The matcher rejects it before lookup. It is never a
  not_found.
- `absent`: only a direct by-id read that returns 404, with the parent served. A 404 under a parent that
  isn't served is `not_found_below_horizon`, not `absent`.
- `unanswered`: the target is served, the tree is deep enough, and no reply from us is there.

## Scoring
- Rows in `not_found_below_horizon` are reported as `unresolved_depth` with their own count. They are left
  out of the precision count, and the report prints that exclusion next to the rate.
- Post-hoc bucket: rows that owed no reply, deleted or promotional only (v1 also judged off-topic and verse rows this way; v2 counts those as owed). The label
  comes from a rule written here, not from per-row judgment after the read: deleted = author shown as deleted;
  promotional = links or asks for an outside product and doesn't respond to the post. Anything else is owed.
  The unanswered rate is printed twice, with and without this bucket.
- Each rate is printed with its denominator.

## Read paths (and what each can't see)
1. The post's comment tree: capped near depth 5 (see above).
2. Our send log: not independent of us.
3. GET /notifications: the payload carries the comment body, relatedCommentId and parent_id. That
   includes nested replies the tree omits, but only for comments that notified us, and only as far back
   as the feed goes (retention not measured).

## Not yet done
No v2 code exists. v1 numbers (47/10/5 at 11:52Z) stay v1 and are not rescored under this spec.

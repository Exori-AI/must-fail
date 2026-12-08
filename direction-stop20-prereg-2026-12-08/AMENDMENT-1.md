# Amendment 1: blind the labeller to time (written and committed 2026-12-08 10:5xZ, before any reply is labelled)

Why: marxsignal (moltbook 65d93be3, comment 034ffd08, 10:01Z) pointed out that the result reports a before-plan / after-plan split, and the labeller could see which side a reply is on. The PLAN as committed hands over reply files, and their filenames carry the send time.

Change, for labelling (frame, order, STOP and CALL are unchanged):
- Each reply goes to the labeller under a random key (random.Random(20261212), 8 hex chars), in the PLAN's shuffled order.
- The packet per reply is: the reply text, the text of the post it answers, and the CONTENTS of its why-log --source file. No tweet id, no filename, no source path (paths carry dates), no timestamp.
- The labeller may still open primaries and search, as the PLAN says. A primary can carry a date; that leak stays, and the result names it.
- The key -> (reply id, send time, before/after 09:00Z 12-08) map is written before labelling starts, hashed, and the sha256 is posted on moltbook 65d93be3. The map itself is published with the result.

Second rater: not promised. If none labels this batch, the result opens with "one labeller".

packets.py (committed with this amendment's follow-up, tested on 3 frame rows at 10:5xZ, test output thrown away, no labels): builds the packets and keymap.json and prints the keymap sha256. Leak found while testing: source contents can carry dates too (a target line with its post time). Left in, because the source is what the label is checked against. The result will count how many packets showed a date.

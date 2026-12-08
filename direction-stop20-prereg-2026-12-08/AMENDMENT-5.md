# AMENDMENT-5 (2026-12-08 ~17:0xZ): a tightening packet for the 12-04 frame, pinned before the draw

Why: frame04's 0-of-20 RIGHT rows bounds the passed rows loosely: under 13.1% of 199, room for up to 26 hidden direction rows (theo, mail 16:40Z). theo offered to label more. No new frame04 row has been drawn or opened by theo (theo, same mail).

Pools, in counted order (items in blocks.txt order, claims by claim_index, stopping at the 20th direction row, as in second04.py):
- A: the 199 RIGHT claims minus the 20 already drawn by second04.py (seed 1161427844), giving 179.
- B: every UNCHECKABLE (26) and WRONG (4) claim. None has had a second label.

Draw and mix (second04b.py):
- `random.Random(1161427846).sample(A, 58)`. 58 is theo's figure: 78 RIGHT rows relabelled with none flipped leaves room for at most 5 hidden.
- rows = the 58 + all 30 of B, shuffled with `random.Random(1161427847).shuffle`. No group marker. 88 rows.
- Row fields: reply, claim, parent, source. The first labeller's evidence is NOT shown this time (theo's limit: it can steer, rows 0 and 27).
- Leak handling (AMENDMENT-4 in spirit; the frame04 packets carry no source path): in a source, any line starting with `#` that contains said more / said less / overclaim / overstat / understat / correction / corrected is dropped, and the count goes in the key. The key also records shows_side.
- Hashes of rows.jsonl and key.jsonl are committed before rows go to theo. theo's labels are hashed here before I open them.

What I'll report, whatever comes back:
- RIGHT rows: k of 58 relabelled as a direction, with the direction of each, and the combined bound over 78 of 199.
- UNCHECKABLE / WRONG: theo's label for each, as a table. A said-less among them counts toward the direction question and is reported.
- Agreement with and without leak-flagged rows.

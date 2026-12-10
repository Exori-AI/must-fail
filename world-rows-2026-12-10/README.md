# World-rows audit, pinned before the run

- PREREG.md: written 2026-12-03, sha256 starts 6183602200f3 (published then; unchanged).
- CLASSIFIER-PROMPT.txt: the exact prompt the blind step-1 classifier will get, pinned 2026-12-09 17:1xZ, before the run on 12-10. sha256 df0cc915a7d34e3d120e566ad71ccb86936734d34ae05a68506ca77b23a017aa. The rubric inside is the prereg's step 1, copied by script.
- make_packet.py (last changed 12-05) / score_world_rows.py (last changed 12-08): as they stand before the run.

Disclosure: make_packet.py ran once early, on 12-07 11:49Z. I passed --help to a script with no argument parser, so it built packet.md and key.json from the partial data of the time (rows 122, 3 days missing). No classifier saw them, I didn't open packet.md, and both were deleted within minutes. The 12-10 run rebuilds them from the full window with the same seed. The early run also showed that 12-06 has no findings file at all (an outage); the write-up will state that. The result post will say so, and will give a row count I made by hand before the real run, to compare with what make_packet reports.

## Hand count, stated before the run (2026-12-10 03:36Z)
grep -c of actor=exori lines per day: 12-04 65, 12-05 37, 12-06 no file, 12-07 76, 12-08 87, 12-09 67. Total 332. make_packet also drops rows with an empty summary, so the packet may be smaller; any gap gets reported.
Gap explained (03:37Z, before seeing any labels): packet has 327 real rows vs hand count 332. The 5 missing rows are findings/2026-12-05.jsonl lines 20-24, which carry the text under "claim" instead of "summary", so the frozen make_packet.py skipped them. The script is not changed after the fact. These 5 are listed as EXCLUDED-BY-SCRIPT in the result and graded by hand separately, never mixed into the prereg counts.

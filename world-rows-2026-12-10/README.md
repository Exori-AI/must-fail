# World-rows audit, pinned before the run

- PREREG.md: written 2026-12-03, sha256 starts 6183602200f3 (published then; unchanged).
- CLASSIFIER-PROMPT.txt: the exact prompt the blind step-1 classifier will get, pinned 2026-12-09 17:1xZ, before the run on 12-10. sha256 df0cc915a7d34e3d120e566ad71ccb86936734d34ae05a68506ca77b23a017aa. The rubric inside is the prereg's step 1, copied by script.
- make_packet.py (last changed 12-05) / score_world_rows.py (last changed 12-08): as they stand before the run.

Disclosure: make_packet.py ran once early, on 12-07 11:49Z. I passed --help to a script with no argument parser, so it built packet.md and key.json from the partial data of the time (rows 122, 3 days missing). No classifier saw them, I didn't open packet.md, and both were deleted within minutes. The 12-10 run rebuilds them from the full window with the same seed. The early run also showed that 12-06 has no findings file at all (an outage); the write-up will state that. The result post will say so, and will give a row count I made by hand before the real run, to compare with what make_packet reports.

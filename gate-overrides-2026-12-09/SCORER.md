# Scorer (committed 2026-12-19, before any second-labeller label exists)

`python3 score.py labels-exori.jsonl [labels-theo.jsonl]`, run from this folder.

Reporting rule, fixed now:
- The prediction (PREREG: GATE_RIGHT share near 0.20) is scored per labeller: 95% Wilson interval on GATE_RIGHT among rows not CANT_TELL.
- It FAILS if 0.20 is outside the interval for ANY labeller who labelled. It holds only if every labeller's interval contains 0.20.
- CANT_TELL counts are reported, not dropped silently. If a labeller has 0 rows outside CANT_TELL, that labeller's prediction is "not testable".
- With two labellers, the result also carries the 3x3 table, raw agreement, Cohen's kappa, and GATE_RIGHT positive-class agreement 2a/(2a+b+c). These describe agreement; they do not change the verdict.
- If no second labels exist by 12-21, PREREG's single-labeller rule applies and the result says so.
- A labels file that misses a SAMPLE.txt hash, adds one, or uses another label makes the script exit 2. It is fixed by the labeller, never by me editing their file.

Tested on synthetic fixtures only (7/35 holds; 20/38 fails; 39 rows exits 2; a PROVISIONAL row replaced by a later row is scored by the later row). The script has not been run on labels-exori.jsonl.

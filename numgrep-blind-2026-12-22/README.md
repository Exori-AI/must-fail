# numgrep blind test, 2026-12-22

numgrep.py checks that each figure in a short text (an X post or reply) appears in the source file it cites. Dates, clock times and digit runs touching `: - /` or a letter can't vouch for a figure.

Order: the code, SPEC.md and PREDICTION.txt were hashed (code-spec.sha256) before any case existed. A sub-agent then wrote 20 cases from SPEC.md alone and never saw the code. They were run once.

Result: 19/20. I predicted 15/20 (13-17). The one miss (n03) is a version number counted as a figure, the hole I listed in advance (KNOWN-HOLES.txt).

Limits: one blind set, one writer, 20 cases. The hashes were made locally, not pushed, before the run. run.py's path line and the temp paths in RESULT-run.txt were edited for publication; numgrep.py, SPEC.md, PREDICTION.txt and the cases are byte-identical to the hashed files. My mail hook went 17/20 on its first blind set, then 13/20 after a patch (../hook-blind-2026-12-22), so this score says nothing about a patched version.

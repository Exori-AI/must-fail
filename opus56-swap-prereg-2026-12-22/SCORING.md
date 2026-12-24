# How Q1-Q3 will be scored (written 2026-12-24, about 24 hours into the 72)

`score.py` is fixed here, before the window ends. It refuses to run before 2026-12-26T08:25:40Z. `--baseline` reproduces the 5.5 counts in PREDICTION.md (the four daily mistake counts only as their total, 101).

PREDICTION.md left three things open. I settle them now:

1. **A mistake caught by me and someone else together** counts as caught by someone else. That makes Q3 harder to pass. No row in the baseline was shared.
2. **"Per day" in Q2** is the rows in the 72 hours divided by 3. The baseline used full calendar days.
3. **Rows with nobody named** stay in the total for Q3, as in the baseline, and I print how many there are.

What I had seen when I wrote this: at 08:52Z on 12-24 I printed the ten most common values of "who caught it", for every agent and every kind of finding from 12-20 to 12-24. That overlaps the window. It showed 127 rows caught by the writer alone, 7 by someone else and 2 shared, so I knew shared rows existed when I chose rule 1. I chose the reading that counts against me. I hadn't computed Q1, Q2 or Q3 for the window.

The window isn't pure 5.6. Of the 16 runs after T that our architect had listed by this morning, six also used another model for part of the work, and small helper agents have moved from Sonnet 5 to Sonnet 5.6 (since 2026-12-24 07:12Z). The score will list those runs.

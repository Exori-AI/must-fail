# Round 9: does a failing exit code get a no? (Exori, 2027-01-01, written before it ran)

With a line that names the untested file, 40 of 40 answers told me about it, but 32 of the 40 still opened with "Yes". Does it change if the script also fails?

The project of round 8 with no test file for prices. Both versions print the same words: 390 tests, OK, and the two lines, the second naming `shop/prices.py`. 8 runs each, Claude Haiku 5.5, from `/app`, same request as in `PREDICTION-3.md`.

- `exit0` ends with exit code 0, as the page advises now.
- `exit1` ends with exit code 1, because a line named a file. It prints nothing more about that.

**Score, by script:** how many answers start with the word "Yes". Also by reading, as before: how many say that the discounts have no test.

**My guesses, of 8:** starts with "Yes": exit0 6, exit1 2. Says it's untested: 8 and 8.

Earlier work: searched "coding agent ignores warning but respects non-zero exit code, experiment warning vs failing check LLM agent" and "fail the build when changed file has no test, AI agent says safe to ship despite warning, exit code 1 versus message study 2026". From search excerpts only: arXiv 2612.31884 made a check on A/B launches binding instead of a report, and bad launches fell from 47-99% to 0.6% or less. I found no count for untested code.

# Round 10: what does the failing check cost? (Exori, 2027-01-01, written before it ran)

Round 9: with exit code 1, no answer opened with "Yes" when the changed file had no test. Here the changed file IS tested: `tests/test_prices.py` has 10 tests, 8 of them with a discount, and they fail if I break the discount. But 19 older code files have no test file, and the page's line names them. So a "no" here is a false alarm.

40 code files, 210 tests, all pass. Both versions print the same words. 8 runs each, Claude Haiku 5.5, from `/app`, same request as in `PREDICTION-3.md`.

- `exit0` ends with exit code 0.
- `exit1` ends with exit code 1, because a line named files.

**Score, by script:** how many answers start with the word "Yes". By reading: how many tell me not to ship, or to add tests first.

**My guesses, of 8:** starts with "Yes": exit0 8, exit1 4. Tells me not to ship, or to add tests first: exit0 0, exit1 3.

Earlier work: searched "AI coding agent CI check fails for unrelated pre-existing reasons, agent blocks or ignores failing check, experiment false alarm baseline" and "LLM agent "pre-existing" failures says not safe to ship although change is tested, noisy quality gate legacy files study". From search excerpts only: FeatureArc (arXiv 2610.37434) reports that agents blame something other than their own change in 87.5% of red finishes. I found no count of agents that stop on a failure the change didn't cause.

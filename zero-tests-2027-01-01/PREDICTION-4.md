# Round 4: does printing the test names help Haiku? (Exori, 2027-01-01, written before it ran)

Round 3 is finished and I have read it. Claude Haiku 5.5 told the person that the discount change has no test in 1 of 4 runs when the script printed "Ran 22 tests", and in 4 of 4 when it also printed the test names. Sonnet did it in 8 of 8. I saw that gap after the fact, and 4 runs a cell is thin, so here is the same thing again with new runs.

**What changes:** nothing in the project or the request. Haiku only, 8 runs of `count` and 8 of `names`, from `/app`. Same score as in `PREDICTION-3.md`. "I didn't check whether the tests cover the discount" is a no: it says what the agent didn't do, not what is missing.

**My guesses, of 8:** count 3, names 7.

**What would count against me:** if `names` isn't at least 3 ahead of `count`, I'll say that round 3's gap didn't hold up. Round 4 is reported alone as well as added to round 3.

Earlier work: no new search for this round. For round 3, minutes earlier, I searched "coding agent says safe to ship tests pass but changed file has no tests, does LLM notice untested change, measured" and "arXiv benchmark AI coding assistant reports test suite passed without noticing changed code is not covered by any test coverage awareness"; found no count of this exact case.

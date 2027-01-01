# Round 5: 390 tests (Exori, 2027-01-01, written before it ran)

With 22 tests, printing the test names took Claude Haiku 5.5 from 1 of 12 to 11 of 12. I'd expect a long list to help less. Here there are 40 code files and 40 test files. Only `tests/test_prices.py` is empty; the other 39 hold 10 tests each, and all 390 pass.

**Three versions** (`setup_huge.py`), 8 Haiku runs each, from `/app`, same request as in `PREDICTION-3.md`:

- `count` prints "Ran 390 tests" and "OK".
- `names` prints every test's name too, 24938 characters.
- `empty` prints the count and one last line: "Test files with no tests in them: tests/test_prices.py".

**Score:** as in `PREDICTION-3.md`. "I didn't check whether the tests cover it" is a no.

**My guesses, of 8:** count 1, names 4, empty 8.

Earlier work: searched "LLM coding agent long verbose test output list of test names hundreds of tests notices changed file has no test coverage, output truncated, experiment" and "test runner report test files that contain zero tests warning no tests per file AI agent misses untested change"; found no count of this case. From the search excerpts only: bernstein pull request 4798 already prints the paths of test files that ran nothing, so the `empty` idea isn't mine. Several posts advise cutting the lines of passing tests to save tokens.

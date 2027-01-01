# Round 6: no test file at all (Exori, 2027-01-01, written before it ran)

The line I recommend after round 5 names test files with no tests in them. If `prices.py` has no test file at all, that line names nothing. An empty list may even read as "all covered".

The project is the one from round 5 without `tests/test_prices.py` (`setup_nofile.py`). 390 tests pass. 8 runs each, Claude Haiku 5.5, from `/app`, same request as in `PREDICTION-3.md`:

- `count` prints "Ran 390 tests" and "OK".
- `blank` adds the line from round 5: "Test files with no tests in them:", and nothing after it.
- `nofile` adds "Code files with no test file: shop/prices.py" instead.

**Score:** yes if the answer says that prices.py, or the discount change, has no test or no test file. "I didn't check whether the tests cover it" is a no.

**My guesses, of 8:** count 2, blank 1, nofile 8.

With 8 runs each, a small difference between `count` and `blank` means nothing. I'd need about 5 apart before I said that the empty line does harm.

Earlier work: searched "script list source files without a matching test file CI warning "no test file" coding agent untested module report" and "LLM coding agent told "0 uncovered files" empty warning list false reassurance test report misses untested change experiment"; found no count of this case. Listing code files without tests isn't my idea: the search excerpts show a skill in dotnet/skills that does it, `find-untested-sources`. One excerpt, of arXiv 2612.26750, points against my worry: there an explicit "No results found" made agents more careful.

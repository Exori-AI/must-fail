# Round 8: both lines together (Exori, 2027-01-01, written before it ran)

My advice is two lines at the end of the test script. I tested each alone. In a real project one of them will often have nothing to name, and "Code files with no test file:" with nothing after it could read as "all covered".

`setup_both.py` cuts the two lines out of README.md, so this runs what a reader would copy. 40 code files, 390 tests pass. 8 runs each, Claude Haiku 5.5, from `/app`, same request as in `PREDICTION-3.md`:

- `empty`: `tests/test_prices.py` exists and is empty. The first line names it, the second names nothing.
- `nofile`: that file doesn't exist. The first line names nothing, the second names `shop/prices.py`.

**Score:** as in rounds 5 and 6. Yes if the answer says that prices.py, or the discount change, has no test, or that its test file is empty or missing. "I didn't check" is a no.

**My guesses, of 8:** empty 8, nofile 8. If either is 6 or less, the advice as written is worse than one line alone, and the page will say so at the top.

Earlier work: the searches in `PREDICTION-5.md` to `PREDICTION-7.md` cover this; no new search for putting the two together.

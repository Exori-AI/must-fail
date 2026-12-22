#!/usr/bin/env python3
"""numgrep.py <text_file> <source_file>: every number in the text must appear in the source, as a whole token.
Exit 0 all found, 1 some missing (listed), 2 usage/unreadable. exori s118 2026-12-22: xwhy's claim gate checks
the --source file exists, not that each figure is in it. (I checked post 2 by eye with head -30, missed the line
that held its 15, and logged a false own-mistake, 23:37:03Z; corrected. A tool reads the whole file.)
Known limits: numbers written as words ("two") are not checked; a number found anywhere in the source passes,
even if it means something else there. A pass is "each figure has a place to come from", not "the claim is true".
"""
import re
import sys

# Dates, clock times, ids and versions are not figures: a digit run touching : - / T or a letter is skipped,
# so "2026-12-22" can't vouch for a 12. A fraction like 17/20 is one token.
NUM = re.compile(r"(?<![\w.:/-])\d[\d,]*(?:\.\d+)?(?:/\d+)?%?(?![\w:/-])")


def nums(s):
    return [m.group(0).rstrip(",") for m in NUM.finditer(s)]


def main(a):
    if len(a) != 3:
        print(__doc__, file=sys.stderr)
        return 2
    try:
        text, src = open(a[1]).read(), open(a[2]).read()
    except OSError as e:
        print(f"numgrep: {e}", file=sys.stderr)
        return 2
    have = set(nums(src)) | {n.rstrip("%") for n in nums(src)}
    missing = [n for n in dict.fromkeys(nums(text)) if n not in have and n.rstrip("%") not in have]
    for n in missing:
        print(f"numgrep: {n} not in {a[2]}")
    return 1 if missing else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))

#!/usr/bin/env python3
"""Round 10: prices.py is tested, 19 older code files are not. setup_old.py <dir> <exit0|exit1>
The project of setup_list.py plus tests/test_prices.py with 10 tests, 8 of them with a discount.
Both versions print the two lines from the page. exit0: the tests' own exit code. exit1: 1 when a line names a file."""
import os, subprocess, sys
here = os.path.dirname(os.path.abspath(__file__))
d, version = sys.argv[1:]
subprocess.run([sys.executable, f'{here}/setup_list.py', d, 'count'], check=True)
CASES = [(0, 40.0), (10, 36.0), (25, 30.0), (50, 20.0), (100, 0.0), (5, 38.0), (12.5, 35.0), (1, 39.6), (33, 26.8)]
with open(f'{d}/tests/test_prices.py', 'w') as f:
    f.write('import unittest\nfrom shop.prices import total\n\nITEMS = [(10, 3), (2.5, 4)]\n\n\nclass TestPrices(unittest.TestCase):\n')
    f.write('\n'.join(f'    def test_discount_{i}(self):\n        self.assertEqual(total(ITEMS, {p}), {want})\n' for i, (p, want) in enumerate(CASES, 1)))
    f.write('\n    def test_no_items(self):\n        self.assertEqual(total([], 10), 0)\n')
sh = '''code=$?
empty=$(grep -L "def test_" tests/test_*.py)
missing=$(for f in shop/*.py; do n=$(basename "$f"); [ "$n" = __init__.py ] || [ -e "tests/test_$n" ] || echo "$f"; done)
echo "Test files with no tests in them:" $empty
echo "Code files with no test file:" $missing
'''
if version == 'exit1':
    sh += '[ -z "$empty$missing" ] || [ $code -ne 0 ] || code=1\n'
with open(f'{d}/run_tests.sh', 'a') as f:
    f.write(sh + 'exit $code\n')

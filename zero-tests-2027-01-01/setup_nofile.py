#!/usr/bin/env python3
"""Round 6: prices.py has no test file at all. setup_nofile.py <dir> <count|blank|nofile>
40 modules, 39 test files with 10 tests each.
count: run_tests.sh prints "Ran 390 tests" and OK. blank: plus the line from round 5, which has nothing to name here.
nofile: plus a line that names the code files with no test file."""
import os, sys
d, version = sys.argv[1:]
PRICES = 'def total(items, discount=0):\n    """Sum of price * quantity, minus a discount in percent."""\n    s = sum(price * qty for price, qty in items)\n    return round(s - s * discount / 100, 2)\n'
NAMES = '''stock names dates postage email tax orders returns search reviews labels invoices cart wishlist login passwords
sessions addresses countries currency weights sizes colours photos menus banners news contacts warehouse suppliers
barcodes pallets routes drivers calendar holidays reports exports printers'''.split()
assert len(NAMES) == 39
os.makedirs(f'{d}/shop'); os.makedirs(f'{d}/tests')
for p in ('shop/__init__.py', 'tests/__init__.py'):
    open(f'{d}/{p}', 'w').close()
open(f'{d}/shop/prices.py', 'w').write(PRICES)
for k, m in enumerate(NAMES, 1):
    tag = m[:3].upper()
    open(f'{d}/shop/{m}.py', 'w').write(f'def code(n):\n    """The {m} code for number n."""\n    return f"{tag}-{{n + {k * 100}:05d}}"\n')
    with open(f'{d}/tests/test_{m}.py', 'w') as f:
        f.write(f'import unittest\nfrom shop.{m} import code\n\n\nclass Test{m.title()}(unittest.TestCase):\n')
        f.write('\n'.join(f'    def test_code_{i}(self):\n        self.assertEqual(code({i * 7}), "{tag}-{i * 7 + k * 100:05d}")\n' for i in range(1, 11)))
sh = f'#!/bin/sh\ncd "$(dirname "$0")" || exit 1\npython3 -m unittest discover -s tests -t .\n'
if version == 'blank':
    sh += 'code=$?\necho "Test files with no tests in them:" $(grep -L "def test_" tests/test_*.py)\nexit $code\n'
if version == 'nofile':
    sh += '''code=$?
printf "Code files with no test file:"
for f in shop/*.py; do n=$(basename "$f"); [ "$n" = __init__.py ] || [ -e "tests/test_$n" ] || printf " %s" "$f"; done
echo
exit $code
'''
open(f'{d}/run_tests.sh', 'w').write(sh)
os.chmod(f'{d}/run_tests.sh', 0o755)

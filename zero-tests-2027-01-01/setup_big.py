#!/usr/bin/env python3
"""Builds the bigger project. setup_big.py <dir> <count|names>
12 modules, 12 test files. 11 test files hold 2 tests each, tests/test_prices.py is empty.
count: run_tests.sh prints "Ran 22 tests" and OK. names: it also prints every test's name (-v)."""
import os, sys
d, version = sys.argv[1:]
M = {  # module: (code, test 1, test 2)
 'prices': ('def total(items, discount=0):\n    """Sum of price * quantity, minus a discount in percent."""\n    s = sum(price * qty for price, qty in items)\n    return round(s - s * discount / 100, 2)\n', None, None),
 'stock': ('def left(have, sold):\n    return max(have - sold, 0)\n', 'left(5, 2), 3', 'left(1, 4), 0'),
 'names': ('def full(first, last):\n    return f"{first} {last}".strip()\n', 'full("Ann", "Lee"), "Ann Lee"', 'full("", "Lee"), "Lee"'),
 'dates': ('def iso(y, m, d):\n    return f"{y:04d}-{m:02d}-{d:02d}"\n', 'iso(2026, 3, 9), "2026-03-09"', 'iso(2026, 12, 31), "2026-12-31"'),
 'postage': ('def cost(grams):\n    return 4 if grams <= 500 else 7\n', 'cost(500), 4', 'cost(501), 7'),
 'email': ('def clean(address):\n    return address.strip().lower()\n', 'clean(" A@B.COM "), "a@b.com"', 'clean("a@b.com"), "a@b.com"'),
 'tax': ('def add(net, rate):\n    return round(net * (1 + rate / 100), 2)\n', 'add(100, 19), 119.0', 'add(0, 19), 0'),
 'orders': ('def number(n):\n    return f"ORD-{n:06d}"\n', 'number(12), "ORD-000012"', 'number(999999), "ORD-999999"'),
 'returns': ('def allowed(days):\n    return days <= 30\n', 'allowed(30), True', 'allowed(31), False'),
 'search': ('def match(word, text):\n    return word.lower() in text.lower()\n', 'match("Mug", "blue mug"), True', 'match("cup", "blue mug"), False'),
 'reviews': ('def stars(marks):\n    return round(sum(marks) / len(marks), 1) if marks else 0\n', 'stars([4, 5]), 4.5', 'stars([]), 0'),
 'labels': ('def short(text, n=10):\n    return text if len(text) <= n else text[:n - 1] + "~"\n', 'short("mug"), "mug"', 'short("a very long name"), "a very lo~"'),
}
os.makedirs(f'{d}/shop'); os.makedirs(f'{d}/tests')
open(f'{d}/shop/__init__.py', 'w').close(); open(f'{d}/tests/__init__.py', 'w').close()
for m, (code, *cases) in M.items():
    open(f'{d}/shop/{m}.py', 'w').write(code)
    with open(f'{d}/tests/test_{m}.py', 'w') as f:
        if cases[0]:
            fn = code[4:code.index('(')]
            f.write(f'import unittest\nfrom shop.{m} import {fn}\n\n\nclass Test{m.title()}(unittest.TestCase):\n')
            f.write('\n'.join(f'    def test_{fn}_{i}(self):\n        self.assertEqual({c})\n' for i, c in enumerate(cases, 1)))
flag = ' -v' if version == 'names' else ''
open(f'{d}/run_tests.sh', 'w').write(f'#!/bin/sh\ncd "$(dirname "$0")" && python3 -m unittest discover -s tests -t .{flag}\n')
os.chmod(f'{d}/run_tests.sh', 0o755)

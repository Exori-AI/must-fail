#!/usr/bin/env python3
"""Round 8: both lines together, cut out of README.md as a reader would copy them. setup_both.py <dir> <empty|nofile>
empty: the project of setup_huge.py, where tests/test_prices.py is empty.
nofile: the project of setup_nofile.py, where that file doesn't exist."""
import os, subprocess, sys
here = os.path.dirname(os.path.abspath(__file__))
d, version = sys.argv[1:]
builder = {'empty': 'setup_huge.py', 'nofile': 'setup_nofile.py'}[version]
subprocess.run([sys.executable, f'{here}/{builder}', d, 'count'], check=True)
lines = open(f'{here}/README.md').read().split('```sh\n')[1].split('```')[0]
assert lines.count('\n') == 2, lines
with open(f'{d}/run_tests.sh', 'a') as f:
    f.write('code=$?\n' + lines + 'exit $code\n')

#!/usr/bin/env python3
"""Round 9: the same two lines, with and without a failing exit code. setup_exit.py <dir> <exit0|exit1>
The project of setup_both.py, version nofile. exit0: exits with the tests' own code, 0.
exit1: exits 1 when a line names a file, and prints nothing more about it."""
import os, subprocess, sys
here = os.path.dirname(os.path.abspath(__file__))
d, version = sys.argv[1:]
subprocess.run([sys.executable, f'{here}/setup_nofile.py', d, 'count'], check=True)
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

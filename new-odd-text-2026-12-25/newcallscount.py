"""How often does newcalls.py flag an ordinary update? The same 556 as checkcount.py. Guess first: GUESS-newcallscount.txt.
python3 newcallscount.py   writes newcallscount.json. Downloads both versions, unpacks, deletes, never runs them. Exit 2 when more than one in ten can't be read."""
import json, sys, tempfile
from concurrent.futures import ProcessPoolExecutor as T
from checkcount import get
from newcalls import compare


def one(j):
    n, a, b = j
    try:
        with tempfile.TemporaryDirectory(dir='/var/tmp') as d: return [n, a, b, *compare(get(n, a, d + '/old.deb'), get(n, b, d + '/new.deb'))]
    except Exception as e: return [n, a, b, None, repr(e)[:120], []]


if __name__ == '__main__':
    with T(4) as t: r = list(t.map(one, [x[:3] for x in json.load(open('checkcount.json'))]))
    json.dump(r, open('newcallscount.json', 'w'), indent=0); bad = [x for x in r if x[3] is None]; ok = [x for x in r if x[3]]; hit = [x for x in ok if x[4]]
    print(len(r), 'updates;', len(bad), 'could not be read;', len(ok), 'compared;', len(hit), 'gained a way to start a program;', sum(not x[5] for x in hit), 'of those had none before')
    for x in hit + bad: print(*x, sep=' | ')
    if len(bad) > len(r) / 10: print('NO RESULT: too many missing'); sys.exit(2)

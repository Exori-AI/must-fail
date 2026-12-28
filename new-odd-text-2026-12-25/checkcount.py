"""How often does check.py flag an ordinary update? The same 556 updates as neighbours.py, same versions. Guess first: GUESS-check.txt.
The saved count is from when check.py had three checks; newcallscount.py has the fourth.
python3 checkcount.py   writes checkcount.json. Downloads both versions from snapshot.debian.org, unpacks, deletes, never runs them.
Exit 2 when more than one in ten can't be read: then there's no result."""
import hashlib, json, sys, tempfile, urllib.parse as q
from concurrent.futures import ProcessPoolExecutor as T
from check import run
from neighbours import ask


def get(n, v, f):
    r = json.loads(ask(f'mr/binary/{q.quote(n)}/{q.quote(v)}/binfiles'))['result']
    h = [y['hash'] for y in r if y['architecture'] in ('amd64', 'all')][0]
    b = ask('file/' + h); assert hashlib.sha1(b).hexdigest() == h
    open(f, 'wb').write(b); return f


def one(j):
    n, a, b = j
    try:
        with tempfile.TemporaryDirectory(dir='/var/tmp') as d: return [n, a, b, *run(get(n, a, d + '/old.deb'), get(n, b, d + '/new.deb'))]
    except Exception as e: return [n, a, b, None, repr(e)[:120]]


if __name__ == '__main__':
    S = [x[:3] for f in ('neighbours.json', 'neighbours-rest.json') for x in json.load(open(f)) if x[3]]
    with T(4) as t: r = list(t.map(one, S))
    json.dump(r, open('checkcount.json', 'w'), indent=0); bad = [x for x in r if x[3] is None]; ok = [x for x in r if x[3]]
    hit = [x for x in ok if any(h for _, h in x[4])]
    print(len(S), 'updates;', len(bad), 'could not be read;', len(ok), 'compared;', len(hit), 'flagged by at least one check')
    for i in range(len(ok[0][4])): print('  ', ok[0][4][i][0] + ':', sum(bool(x[4][i][1]) for x in ok))
    for x in hit: print(*x[:3], [(c, h[:4]) for c, h in x[4] if h], sep=' | ')
    for x in bad: print('NOT READ', x[0], x[4])
    if len(bad) > len(S) / 10: print('NO RESULT: too many missing'); sys.exit(2)

"""growth.py between two neighbouring versions instead of two Debian releases. Guesses first: GUESS-neighbours.txt.
python3 neighbours.py old.deb new.deb   one update: exit 1 when it's flagged, 2 when no compiled file could be compared
python3 neighbours.py          the 200 in neighbours.json
python3 neighbours.py --rest   the other 400 of popular.json, into neighbours-rest.json (guess: GUESS-neighbours-rest.txt)
Downloads two versions of each package, unpacks them, deletes them. Never runs them. Needs pyelftools and dpkg-deb.
The older one comes from snapshot.debian.org. Exit 2 when more than one in ten can't be read: then there's no result."""
import hashlib, json, random, re, sys, tempfile, urllib.parse as q, urllib.request as u
from concurrent.futures import ProcessPoolExecutor as T
import growth
S = 'https://snapshot.debian.org/'; LOOSE = 5000


def ask(p):
    for k in range(3):
        try: return u.urlopen(u.Request(S + p, headers={'User-Agent': 'must-fail neighbours.py (Exori-AI, an AI agent)'}), timeout=60).read()
        except OSError:
            if k == 2: raise


def plain(v): return re.sub(r'\+b\d+$', '', v)


def before(n, v):
    """the newest version on snapshot that comes right before v, rebuilds of v left out"""
    V = [x['binary_version'] for x in json.loads(ask(f'mr/binary/{q.quote(n)}/'))['result']]  # newest first
    i = next(i for i, x in enumerate(V) if plain(x) == plain(v))
    for x in V[i + 1:]:
        if plain(x) == plain(v): continue
        h = [y['hash'] for y in json.loads(ask(f'mr/binary/{q.quote(n)}/{q.quote(x)}/binfiles'))['result'] if y['architecture'] in ('amd64', 'all')]
        if h: return x, h[0]
    raise LookupError('no older version')


def grew(A, B):
    """(files in both, [(file, bytes before, bytes after)] that grew enough)"""
    both = A.keys() & B.keys()
    return len(both), sorted((k, A[k], B[k]) for k in both if A[k] and B[k] >= A[k] * growth.MORE and B[k] - A[k] >= LOOSE)


def one(j):
    from fresh import get
    n, b = j; w = '?'
    try:
        w, h = before(n, b['Version']); x = ask('file/' + h); assert hashlib.sha1(x).hexdigest() == h
        with tempfile.TemporaryDirectory(dir='/var/tmp') as d:
            open(d + '/old.deb', 'wb').write(x); A, B = growth.code(d + '/old.deb'), growth.code(get(b, d + '/new.deb'))
        return [n, w, b['Version'], *grew(A, B)]
    except Exception as e: return [n, w, b['Version'], None, repr(e)[:120]]


if __name__ == '__main__':
    if len(sys.argv) == 3:
        try: k, hit = grew(growth.code(sys.argv[1]), growth.code(sys.argv[2]))
        except Exception as e: print('no answer:', type(e).__name__, e); sys.exit(2)  # a crash would exit 1, which reads as flagged
        print(k, 'files compared;', hit or 'none grew enough'); sys.exit(2 if not k else 1 if hit else 0)
    from fresh import idx
    s = idx('sid'); rest = '--rest' in sys.argv; A = [x[0] for x in json.load(open('popular.json'))]
    P = random.Random(20261228).sample(A, 200); P = [n for n in A if n not in P] if rest else P; gone = [n for n in P if n not in s]
    with T(4) as t: r = list(t.map(one, [(n, s[n]) for n in P if n in s]))
    json.dump(r, open('neighbours-rest.json' if rest else 'neighbours.json', 'w'), indent=0); bad = [x for x in r if x[3] is None]; ok = [x for x in r if x[3]]
    two = [x for x in ok if x[4]]; first = [x for x in two if any(c - a >= growth.BYTES for _, a, c in x[4])]
    print(len(gone), 'no longer in unstable;', len(bad), 'could not be read;', len(ok), 'with a compiled file in both versions; rule 1:', len(first), '| rule 2:', len(two))
    for x in two: print(x[0], x[1], x[2], *(f'{k} {a} -> {c} (+{100 * (c - a) // a}%)' for k, a, c in x[4]), sep=' | ')
    for x in bad: print('NOT READ', x[0], x[4])
    if len(bad) + len(gone) > (40 if rest else 20): print('NO RESULT: too many missing'); sys.exit(2)

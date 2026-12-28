"""Rule "A and B" from pathcalls.py on packages it wasn't made from: the next 1,200 most installed ones after the 600 in popular.json.
python3 fresh.py   Downloads two versions of each, unpacks them, deletes them. Never runs them. Guesses first: GUESS-fresh.txt.
A and B are asked of the same file: it starts programs, asks for no mkstemp-like function, has a new open-folder text with a % in it, and asks for chmod, dlopen or exec."""
import json, hashlib, lzma, os, re, tempfile, urllib.request as u
from concurrent.futures import ProcessPoolExecutor as T
import pathcalls
R = 'https://deb.debian.org/debian/'; N = 1200


def idx(s):
    t = lzma.decompress(u.urlopen(R + f'dists/{s}/main/binary-amd64/Packages.xz', timeout=60).read()).decode()
    return {p['Package']: p for p in (dict(re.findall(r'^(Package|Version|Architecture|Filename|Size|SHA256): (.*)$', b, re.M)) for b in t.split('\n\n') if b.strip())}


def get(p, f):
    for k in range(3):
        try: x = u.urlopen(R + p['Filename'], timeout=30).read(); break
        except OSError:
            if k == 2: raise
    assert hashlib.sha256(x).hexdigest() == p['SHA256']
    open(f, 'wb').write(x); return f


def one(j):
    n, a, b = j
    try:
        with tempfile.TemporaryDirectory(dir='/var/tmp') as d:
            ok, r = pathcalls.compare(get(a, d + '/old.deb'), get(b, d + '/new.deb'))
        return n, a['Version'], b['Version'], ok, r
    except Exception as e: return n, a['Version'], b['Version'], None, repr(e)[:120]


if __name__ == '__main__':
    a, b = idx('trixie'), idx('sid'); up = lambda v: re.sub(r'\+b\d+$', '', v)
    seen = {x[0] for f in ('popular.json', 'pairs.json') for x in json.load(open(f))} | {'anacron'}
    C = {n for n in a if n in b and n not in seen and up(a[n]['Version']) != up(b[n]['Version']) and a[n]['Architecture'] == b[n]['Architecture'] == 'amd64'
         and int(a[n]['Size']) < 3000000 and int(b[n]['Size']) < 3000000 and not n.endswith(('-dev', '-dbg'))}
    P = [l.split()[1] for l in u.urlopen(u.Request('https://popcon.debian.org/by_inst', headers={'User-Agent': 'curl/8'}), timeout=60).read().decode('latin1').splitlines() if l[:1].isdigit()]
    S = [n for n in P if n in C][:N]; print(len(S), 'chosen, first and last:', S[0], S[-1], flush=True)
    with T(6) as t: r = list(t.map(one, [(n, a[n], b[n]) for n in S]))
    json.dump(r, open('fresh.json', 'w'), indent=0)
    ok = [x for x in r if x[3]]; f = lambda t: sum(any(t(y) for y in x[4]) for x in ok)
    print(sum(x[3] is None for x in r), 'could not be read;', len(ok), 'pairs with compiled files')
    print('new open-folder text', f(lambda y: 1), '| starts programs', f(lambda y: y[2]), '| A', f(lambda y: y[3]), '| B', f(lambda y: y[4]), '| A and B', f(lambda y: y[3] and y[4]))
    for x in ok:
        for y in x[4]:
            if y[2] or y[4]: print(x[0], y[0], y[1][:3], 'A' if y[3] else '-', 'B' if y[4] else '-', y[5])
    for x in r:
        if x[3] is None: print('NOT READ', x[0], x[4])

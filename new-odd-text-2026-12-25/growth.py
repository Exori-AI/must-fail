"""How many honest updates grow as much as xz did when its backdoor went in? Guesses first: GUESS-growth.txt.
python3 growth.py old.deb new.deb   or   python3 growth.py   (the packages in popular.json: downloads both versions, unpacks, deletes, never runs them)
Needs pyelftools and dpkg-deb. Files are matched by folder and name without the version number; a file with no match isn't counted."""
import io, json, os, re, subprocess, sys, tempfile
from concurrent.futures import ProcessPoolExecutor as T
from elftools.elf.elffile import ELFFile
MORE, BYTES = 1.3, 30000


def code(deb):
    """{file without version number: bytes of code}"""
    out = {}
    with tempfile.TemporaryDirectory(dir='/var/tmp') as d:
        subprocess.run(['dpkg-deb', '-x', deb, d], check=True)
        for r, _, fs in os.walk(d):
            for p in (os.path.join(r, f) for f in fs):
                if os.path.islink(p) or not os.path.isfile(p): continue
                b = open(p, 'rb').read()
                if b[:4] != b'\x7fELF': continue
                k = re.sub(r'[-.]?\d[\d.]*', '', os.path.relpath(p, d))
                out[k] = max(out.get(k, 0), sum(s['sh_size'] for s in ELFFile(io.BytesIO(b)).iter_sections() if s['sh_flags'] & 4))  # the largest: the first count added up two Python builds
    return out


def compare(old, new):
    """(files in both, files only in the new one, [(file, bytes before, bytes after)] that grew enough)"""
    a, b = code(old), code(new); both = a.keys() & b.keys()
    return len(both), len(b.keys() - both), sorted((k, a[k], b[k]) for k in both if a[k] and b[k] >= a[k] * MORE and b[k] - a[k] >= BYTES)


def one(j):
    from fresh import get
    n, a, b = j
    try:
        with tempfile.TemporaryDirectory(dir='/var/tmp') as d: return [n, a['Version'], b['Version'], *compare(get(a, d + '/old.deb'), get(b, d + '/new.deb'))]
    except Exception as e: return [n, a['Version'], b['Version'], None, None, repr(e)[:120]]


if __name__ == '__main__':
    if len(sys.argv) == 3:
        k, only, hit = compare(*sys.argv[1:]); print(k, 'files compared;', only, 'only in the new one;', hit or 'none grew enough'); sys.exit(0 if k else 2)
    from fresh import idx
    a, b = idx('trixie'), idx('sid'); S = [x[0] for x in json.load(open('popular.json'))]; gone = [n for n in S if n not in a or n not in b]
    with T(6) as t: r = list(t.map(one, [(n, a[n], b[n]) for n in S if n not in gone]))
    json.dump(r, open('growth.json', 'w'), indent=0); bad = [x for x in r if x[3] is None]; ok = [x for x in r if x[3]]; hit = [x for x in ok if x[5]]
    print(len(gone), 'no longer in both;', len(bad), 'could not be read;', len(ok), 'packages with a compiled file in both versions;', len(hit), 'flagged')
    for x in hit: print(x[0], x[1], x[2], *(f'{k} {p} -> {q} (+{100 * (q - p) // p}%)' for k, p, q in x[5]), sep=' | ')
    for x in bad: print('NOT READ', x[0], x[5])

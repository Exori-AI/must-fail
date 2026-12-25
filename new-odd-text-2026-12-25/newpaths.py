"""Does an update newly mention a folder anyone can write to, in a program that can start other programs? Unpacks the packages, never runs them.
python3 newpaths.py old.deb new.deb   or   python3 newpaths.py folder   (the *_old.deb and *_new.deb that popular.py leaves in newtext-pairs/)
Needs pyelftools and dpkg-deb. Reads whole texts in compiled files: a path that is put together while the program runs shows nothing."""
import difflib, io, os, re, subprocess, sys, tempfile
from elftools.elf.elffile import ELFFile
from newcalls import RUN
OPEN = re.compile(rb'(?<![\w.])/(?:var/tmp|tmp|dev/shm)(?![\w.-])[^\x00-\x1f\x7f-\xff]*')

def look(deb):
    """how many compiled files; the open-folder texts anywhere; those in files that can start a program"""
    n = 0; every, risky = set(), set()
    with tempfile.TemporaryDirectory() as d:
        subprocess.run(['dpkg-deb', '-x', deb, d], check=True)
        for r, _, fs in os.walk(d):
            for p in (os.path.join(r, f) for f in fs):
                if os.path.islink(p) or not os.path.isfile(p): continue
                b = open(p, 'rb').read()
                if b[:4] != b'\x7fELF': continue
                n += 1; t = {x.decode() for x in OPEN.findall(b)}; every |= t
                s = ELFFile(io.BytesIO(b)).get_section_by_name('.dynsym')
                if t and s and any(y.name in RUN and y['st_shndx'] == 'SHN_UNDEF' for y in s.iter_symbols()): risky |= t
    return n, every, risky

def compare(old, new):
    x, y = look(old), look(new)
    return bool(x[0] and y[0]), sorted(y[1] - x[1]), sorted(y[2] - x[1]), x[1]

def nearest(t, old):
    """the most similar text the old version already had, or None if none is at least 60% alike"""
    return next(iter(difflib.get_close_matches(t, old, 1, 0.6)), None)

if __name__ == '__main__':
    if len(sys.argv) == 3:
        ok, every, risky, old = compare(*sys.argv[1:])
        if not ok: print('no compiled files to compare'); sys.exit(2)
        print('new texts with an open folder:', every or 'none', '| in a file that can start a program:', risky or 'none')
        for t in every: print('  ', t, '| closest text in the old version:', nearest(t, old) or 'none')
    elif len(sys.argv) == 2:
        D = sys.argv[1]; pairs = a = b = 0
        for n in sorted(f[:-8] for f in os.listdir(D) if f.endswith('_new.deb')):
            ok, every, risky, _ = compare(f'{D}/{n}_old.deb', f'{D}/{n}_new.deb'); pairs += ok
            if ok and every: a += 1; b += bool(risky); print(n, every[:4], '| can start a program:', risky[:4] or 'no', flush=True)
        print(pairs, 'pairs with compiled files;', a, 'newly mention an open folder;', b, 'of them in a file that can start a program')
        if not pairs: sys.exit(2)
    else: sys.exit(__doc__)

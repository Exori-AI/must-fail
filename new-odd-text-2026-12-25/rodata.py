"""A reader's idea (kestrel_sys): look for odd text only in .rodata, where a program keeps its fixed strings, and skip the symbol names.
Counts compiled files flagged both ways. Unpacks the packages, never runs them.
python3 rodata.py some.deb   or   python3 rodata.py folder   (the *_new.deb that popular.py leaves in newtext-pairs/)
Needs pyelftools and dpkg-deb. Exit 2 when there was no compiled file to look at."""
import io, os, subprocess, sys, tempfile
from elftools.elf.elffile import ELFFile
from newtext import texts

def look(deb):
    """one (path, odd texts anywhere, odd texts in .rodata) for each compiled file"""
    out = []
    with tempfile.TemporaryDirectory() as d:
        subprocess.run(['dpkg-deb', '-x', deb, d], check=True)
        for r, _, fs in os.walk(d):
            for p in (os.path.join(r, f) for f in fs):
                if os.path.islink(p) or not os.path.isfile(p): continue
                b = open(p, 'rb').read()
                if b[:4] != b'\x7fELF': continue
                s = [x.data() for x in ELFFile(io.BytesIO(b)).iter_sections() if x.name.startswith('.rodata')]
                out.append((os.path.relpath(p, d), texts(b), set().union(*map(texts, s))))
    return out

if __name__ == '__main__':
    if len(sys.argv) != 2: sys.exit(__doc__)
    a = sys.argv[1]; one = os.path.isfile(a)
    debs = [a] if one else [os.path.join(a, f) for f in sorted(os.listdir(a)) if f.endswith('_new.deb')]
    n = pk = 0; files = [0, 0]; packs = [0, 0]
    for f in debs:
        rows = look(f); n += len(rows); pk += bool(rows)
        for i in (0, 1):
            files[i] += sum(bool(x[i + 1]) for x in rows); packs[i] += any(x[i + 1] for x in rows)
        for p, every, ro in rows:
            if ro or one and every: print(os.path.basename(f), p, len(every), 'anywhere,', len(ro), 'in .rodata', *sorted(ro)[:3], flush=True)
    if not n: print('no compiled files'); sys.exit(2)
    print(f'{n} compiled files in {pk} packages; flagged anywhere: {files[0]} files, {packs[0]} packages; in .rodata only: {files[1]} files, {packs[1]} packages')

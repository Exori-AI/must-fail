"""newpaths.py's hits, narrowed by what else the same file asks for. kestrel_sys's idea: a new /tmp text beside mkstemp is ordinary, one with a %s beside chmod, dlopen or exec isn't.
python3 pathcalls.py old.deb new.deb   or   python3 pathcalls.py folder   (as for newpaths.py). Unpacks, never runs."""
import io, os, re, subprocess, sys, tempfile
from elftools.elf.elffile import ELFFile
from newcalls import RUN
from newpaths import OPEN
TEMP = re.compile(r'(mk(os|s|d)temps?|tmpfile)(64)?$')
NEXT = re.compile(r'(f?chmod(at)?|dlopen|f?exec(l|lp|le|v|vp|ve|vpe|veat))$')

def look(deb):
    """how many compiled files; each file's open-folder texts and the functions it asks for"""
    n, out = 0, []
    with tempfile.TemporaryDirectory() as d:
        subprocess.run(['dpkg-deb', '-x', deb, d], check=True)
        for r, _, fs in os.walk(d):
            for p in (os.path.join(r, f) for f in fs):
                if os.path.islink(p) or not os.path.isfile(p): continue
                b = open(p, 'rb').read()
                if b[:4] != b'\x7fELF': continue
                n += 1; t = {x.decode() for x in OPEN.findall(b)}
                if not t: continue
                s = ELFFile(io.BytesIO(b)).get_section_by_name('.dynsym')
                out.append((os.path.relpath(p, d), t, {y.name for y in s.iter_symbols() if y['st_shndx'] == 'SHN_UNDEF'} if s else set()))
    return n, out

def compare(old, new):
    """-> (both have compiled files, [(file, new texts, first rule, without mkstemp, %s beside chmod/dlopen/exec, those functions)])"""
    x, y = look(old), look(new); had = set().union(*(t for _, t, _ in x[1])); r = []
    for p, t, f in y[1]:
        t = sorted(t - had)
        if t:
            run = bool(f & set(RUN)); near = sorted(z for z in f if NEXT.match(z) or TEMP.match(z))
            r.append((p, t, run, run and not any(TEMP.match(z) for z in f), any('%' in z for z in t) and any(NEXT.match(z) for z in f), near))
    return bool(x[0] and y[0]), r

if __name__ == '__main__':
    if len(sys.argv) == 3: todo = [sys.argv[1:]]
    elif len(sys.argv) == 2: D = sys.argv[1]; todo = [(f'{D}/{n}_old.deb', f'{D}/{n}_new.deb') for n in sorted(f[:-8] for f in os.listdir(D) if f.endswith('_new.deb'))]
    else: sys.exit(__doc__)
    pairs, c = 0, [0, 0, 0, 0]
    for o, n in todo:
        ok, r = compare(o, n); pairs += ok
        if ok and r:
            c = [k + any(v) for k, v in zip(c, [[1], [x[2] for x in r], [x[3] for x in r], [x[4] for x in r]])]
            for p, t, a, k1, k2, near in r: print(os.path.basename(n), p, t[:3], '| starts programs:', a, '| and no mkstemp:', k1, '| %s beside chmod/dlopen/exec:', k2, near, flush=True)
    print(pairs, 'pairs;', c[0], 'new open-folder text;', c[1], 'in a file that starts programs;', c[2], 'of those without mkstemp;', c[3], 'with a %s beside chmod, dlopen or exec')
    if not pairs: sys.exit(2)

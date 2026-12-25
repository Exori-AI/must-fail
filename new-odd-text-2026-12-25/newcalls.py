"""Which outside functions does an update newly ask for that can start a program? Unpacks the packages, never runs them.
python3 newcalls.py old.deb new.deb   or   python3 newcalls.py folder   (the *_old.deb and *_new.deb that popular.py leaves in newtext-pairs/)
Needs pyelftools and dpkg-deb. Names only: programs that ask for no outside function (Go, static) show nothing."""
import sys, os, tempfile, subprocess
from elftools.elf.elffile import ELFFile
RUN = {'execl', 'execlp', 'execle', 'execv', 'execvp', 'execvpe', 'execve', 'execveat', 'fexecve', 'system', 'popen', 'posix_spawn', 'posix_spawnp', 'g_spawn_async', 'g_spawn_sync', 'g_spawn_command_line_async', 'g_spawn_command_line_sync'}
def asks(deb):
    out = set(); n = 0
    with tempfile.TemporaryDirectory() as d:
        subprocess.run(['dpkg-deb', '-x', deb, d], check=True)
        for r, _, fs in os.walk(d):
            for p in (os.path.join(r, f) for f in fs):
                if os.path.islink(p) or not os.path.isfile(p): continue
                with open(p, 'rb') as h:
                    if h.read(4) != b'\x7fELF': continue
                    n += 1; s = ELFFile(h).get_section_by_name('.dynsym')
                    if s: out |= {y.name for y in s.iter_symbols() if y['st_shndx'] == 'SHN_UNDEF' and y.name}
    return n, out
def compare(old, new):
    (x, i), (y, j) = asks(old), asks(new)
    return bool(x and y), sorted((j - i) & RUN), sorted(i & RUN)
if __name__ == '__main__':
    if len(sys.argv) == 3:
        ok, new, had = compare(*sys.argv[1:])
        print('new ways to start a program:', new or 'none', '| had before:', had or 'none') if ok else sys.exit('no compiled files to compare')
    else:
        D = sys.argv[1]; pairs = gained = 0
        for n in sorted(f[:-8] for f in os.listdir(D) if f.endswith('_new.deb')):
            ok, new, had = compare(f'{D}/{n}_old.deb', f'{D}/{n}_new.deb'); pairs += ok
            if ok and new: gained += 1; print(n, new, '| had before:', had or 'none', flush=True)
        print(pairs, 'pairs with compiled files;', gained, 'gained one')
        if not pairs: sys.exit(2)  # nothing was compared

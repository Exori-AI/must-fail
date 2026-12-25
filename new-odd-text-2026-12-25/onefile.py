"""No older version to compare with? Flags a compiled file only if it can start a program AND can hash AND holds an odd text. Unpacks the packages, never runs them.
python3 onefile.py some.deb   or   python3 onefile.py folder   (the *_new.deb that popular.py leaves in newtext-pairs/)
Needs pyelftools and dpkg-deb. Sees a hash by the SHA-256 table or by a function name, and only when all three sit in the same file.
With --package the three may sit in different files of the same package."""
import sys, os, re, tempfile, subprocess
from elftools.elf.elffile import ELFFile
from newtext import texts
from newcalls import RUN
TABLE = bytes.fromhex('982f8a4291443771')
HASH = re.compile(r'sha_?2|sha_?512|EVP_(Digest|sha|MD_fetch|Q_digest)|gcry_md|gnutls_hash|blake|g_checksum|crypto_hash', re.I)
def look(deb, whole=False):
    n = 0; out = []; run = hsh = False; words = set()
    with tempfile.TemporaryDirectory() as d:
        subprocess.run(['dpkg-deb', '-x', deb, d], check=True)
        for r, _, fs in os.walk(d):
            for p in (os.path.join(r, f) for f in fs):
                if os.path.islink(p) or not os.path.isfile(p): continue
                with open(p, 'rb') as h:
                    b = h.read()
                    if b[:4] != b'\x7fELF': continue
                    n += 1; s = ELFFile(h).get_section_by_name('.dynsym')
                    asks = {y.name for y in s.iter_symbols() if y['st_shndx'] == 'SHN_UNDEF'} if s else set()
                a = bool(asks & RUN); c = TABLE in b or any(HASH.search(x) for x in asks)
                if not (whole or a and c): continue
                odd = sorted(texts(b)); run |= a; hsh |= c; words |= set(odd)
                if odd and not whole: out.append((os.path.relpath(p, d), odd))
    if whole and run and hsh and words: out = [('the package as a whole', sorted(words))]
    return n, out
if __name__ == '__main__':
    whole = '--package' in sys.argv; a = [x for x in sys.argv[1:] if x != '--package'][0]
    if os.path.isfile(a):
        n, out = look(a, whole)
        if not n: sys.exit('no compiled files')
        for f, odd in out: print(f, *odd, sep='\n  ')
        if not out: print('nothing flagged in', n, 'compiled files')
    else:
        total = hit = 0
        for f in sorted(os.listdir(a)):
            if f.endswith('_new.deb'):
                n, out = look(os.path.join(a, f), whole); total += bool(n); hit += bool(out)
                for p, odd in out: print(f, p, len(odd), 'odd texts:', *odd[:40], flush=True)
        print(total, 'packages with compiled files;', hit, 'flagged')
        if not total: sys.exit(2)  # nothing was looked at

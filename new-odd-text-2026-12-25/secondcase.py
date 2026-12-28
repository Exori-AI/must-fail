"""Do these checks see the other well-known backdoor, xz 2024? Guesses first: GUESS-xz.txt.
python3 secondcase.py   Downloads five versions of liblzma5 from snapshot.debian.org. THREE OF THEM HOLD THE BACKDOOR. Unpacks them, reads them, deletes them, never runs them.
Needs pyelftools and dpkg-deb. Exit 2 when the control fails: then these aren't the right files."""
import hashlib, io, json, os, subprocess, sys, tempfile, urllib.request as u
from elftools.elf.elffile import ELFFile
import newcalls, newpaths, newtext, onefile, pathcalls
S = 'https://snapshot.debian.org/'; V = ['5.4.5-0.3', '5.6.0-0.1', '5.6.0-0.2', '5.6.1-1', '5.6.2-1']
MARK = bytes.fromhex('f30f1efa554889f54c89ce5389fb81e7000000804883ec28488954241848894c2410')  # from the detection script published in March 2024


def get(v, f):
    r = json.loads(u.urlopen(S + f'mr/binary/liblzma5/{v}/binfiles', timeout=60).read())['result']
    h = next(x['hash'] for x in r if x['architecture'] == 'amd64')
    b = u.urlopen(S + 'file/' + h, timeout=60).read(); assert hashlib.sha1(b).hexdigest() == h
    open(f, 'wb').write(b); return f


def body(deb):
    """(has the pattern, size of the code section) of the library itself"""
    with tempfile.TemporaryDirectory() as d:
        subprocess.run(['dpkg-deb', '-x', deb, d], check=True)
        b = next(open(p, 'rb').read() for r, _, fs in os.walk(d) for p in (os.path.join(r, f) for f in fs) if 'liblzma.so' in p and not os.path.islink(p))
    return MARK in b, ELFFile(io.BytesIO(b)).get_section_by_name('.text')['sh_size']


if __name__ == '__main__':
    with tempfile.TemporaryDirectory() as d:
        D = {v: get(v, f'{d}/{v}.deb') for v in V}; B = {v: body(D[v]) for v in V}
        for v in V: print(v, 'pattern:', 'yes' if B[v][0] else 'no', '| code section:', B[v][1], 'bytes | onefile:', onefile.look(D[v])[1] or 'nothing')
        for a, b in [(V[0], x) for x in V[1:4]] + [(V[3], V[4])]:
            print(a, 'to', b, '| odd text:', newtext.new(D[a], D[b])[1] or 'none', '| starts programs:', newcalls.compare(D[a], D[b])[1] or 'none',
                  '| open folder:', newpaths.compare(D[a], D[b])[1] or 'none', '| A and B:', [r for r in pathcalls.compare(D[a], D[b])[1] if r[3] and r[4]] or 'nothing')
    if [B[v][0] for v in V] != [False, True, True, True, False]: print('CONTROL FAILED: not the files I meant'); sys.exit(2)

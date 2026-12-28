"""Do these checks see a third known backdoor, vsftpd 2.3.4 of 2011? Guesses first: GUESS-vsftpd.txt.
python3 thirdcase.py   Downloads the original source and the changed one from GitHub. ONE OF THEM HOLDS THE BACKDOOR. Compiles both with the same flags,
packs them as .deb files, compares, deletes them. Never runs them, nor any script that comes with them,
so an empty stand-in for the password library is enough to link against.
Needs pyelftools, dpkg-deb and a C compiler (CC="..." picks one). Exit 2 when the control fails or something doesn't compile."""
import filecmp, glob, io, os, re, shlex, subprocess, sys, tarfile, tempfile, urllib.request as u
import check, growth, newcalls
URL = 'https://codeload.github.com/nikdubois/vsftpd-2.3.4-infected/tar.gz/'
CLEAN, BAD = '311e7b9a3976f02e5d3274d5dae8df3728a8c221', 'e084c9543947d9509ea74731adca427418604cc2'
CC = shlex.split(os.environ.get('CC', 'cc'))


def source(c, d):
    with tarfile.open(fileobj=io.BytesIO(u.urlopen(URL + c, timeout=60).read())) as t: t.extractall(d, filter='data')
    return glob.glob(d + '/*/')[0]


def pack(src, d):
    """compile, without PAM because its headers are often missing, and wrap as a package"""
    h = src + 'builddefs.h'; t = open(h).read(); open(h, 'w').write(t.replace('#define VSF_BUILD_PAM', '#undef VSF_BUILD_PAM'))
    names = re.findall(r'(\w+)\.o\b', re.search(r'^OBJS.*?\n\n', open(src + 'Makefile').read(), re.S | re.M)[0])
    os.makedirs(d + '/usr/sbin'); os.makedirs(d + '/DEBIAN')
    stub = d + '.stub'; os.mkdir(stub); open(stub + '/c.c', 'w').write('char *crypt(const char *a, const char *b) { return 0; }')
    subprocess.run([*CC, '-shared', '-fPIC', '-Wl,-soname,libcrypt.so.1', '-o', stub + '/libcrypt.so', stub + '/c.c'], check=True)
    subprocess.run([*CC, '-O2', '-w', '-std=gnu89', '-idirafter', src + 'dummyinc', '-o', d + '/usr/sbin/vsftpd', *(f'{src}{n}.c' for n in names), '-Wl,-s', '-L' + stub, '-lcrypt'], check=True)
    open(d + '/DEBIAN/control', 'w').write('Package: vsftpd\nVersion: 2.3.4\nArchitecture: amd64\nMaintainer: test\nDescription: test\n')
    subprocess.run(['dpkg-deb', '-b', d, d + '.deb'], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); return d + '.deb'


if __name__ == '__main__':
    with tempfile.TemporaryDirectory() as d:
        a, b = source(CLEAN, d + '/a'), source(BAD, d + '/b')
        differ = filecmp.cmpfiles(a, b, [os.path.basename(x) for x in glob.glob(a + '*.[ch]')], shallow=False)[1]
        if sorted(differ) != ['str.c', 'sysdeputil.c'] or 'htons(6200)' not in open(b + 'sysdeputil.c').read(): print('CONTROL FAILED: not the sources I meant', differ); sys.exit(2)
        try: old, new = pack(a, d + '/old'), pack(b, d + '/new')
        except (subprocess.CalledProcessError, OSError) as e: print('could not compile:', str(e)[-90:]); sys.exit(2)
        ok, seen, _ = check.run(old, new)
        if not ok: print('nothing compared'); sys.exit(2)
        print('bytes of code:', growth.code(old), '->', growth.code(new))
        for n, h in seen: print('check.py,', n + ':', h or 'quiet')
        print('newcalls.py:', newcalls.compare(old, new)[1] or 'quiet', '| had before:', newcalls.compare(old, new)[2] or 'none')

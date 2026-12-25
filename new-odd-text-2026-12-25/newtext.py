"""Did an update add long random-looking text to a compiled program? Unpacks two .deb files and reads them. Runs nothing.
python3 newtext.py OLD.deb NEW.deb   exit 0: none added, 1: some added, 2: nothing to compare, or a file that can't be unpacked
python3 newtext.py --selftest        plants 1,000 hashes (about 9 in 10 get flagged), and must stay quiet on three harmless texts

A text counts if it is 43 or more base64 characters (43 = a sha256 in base64), has 4 digits, 8 capitals and 8 small letters,
doesn't start with _, no character fills more than a sixth of it, and it isn't an alphabet or a name made of words."""
import collections, os, re, subprocess, sys, tempfile
TOK = re.compile(rb'(?<![A-Za-z0-9_+/-])[A-Za-z0-9_+/-]{43,}(?![A-Za-z0-9_+/-])')

def plain(s):
    run = 1
    for a, b in zip(s, s[1:]):
        run = run + 1 if ord(b) == ord(a) + 1 else 1
        if run >= 6: return True
    return bool(re.search('[a-z]{8}', s))

def odd(s):
    return (not plain(s) and s[0] != '_' and sum(x.isdigit() for x in s) >= 4 and sum(x.isupper() for x in s) >= 8
            and sum(x.islower() for x in s) >= 8 and max(collections.Counter(s).values()) <= len(s) / 6)

def texts(data): return {t for t in (m.decode() for m in TOK.findall(data)) if odd(t)}

def read(deb):
    """(number of compiled files, odd texts in them)"""
    n, out = 0, set()
    with tempfile.TemporaryDirectory() as d:
        subprocess.run(['dpkg-deb', '-x', deb, d], check=True)
        for folder, _, names in os.walk(d):
            for f in (os.path.join(folder, x) for x in names):
                if os.path.islink(f) or not os.path.isfile(f): continue
                data = open(f, 'rb').read()
                if data[:4] == b'\x7fELF': n += 1; out |= texts(data)
    return n, out

def new(old, latest):
    (a, was), (b, now) = read(old), read(latest)
    return bool(a and b), sorted(now - was)

if __name__ == '__main__':
    if sys.argv[1:] == ['--selftest']:
        import base64, hashlib
        plant = [base64.urlsafe_b64encode(hashlib.sha256(b'%d' % i).digest()).rstrip(b'=') for i in range(1000)]
        got = sum(bool(texts(b'\0Hash for %s: ' + p + b'\0')) for p in plant); bad = not 850 < got < 930
        bad |= any(texts(b'\0' + t + b'\0') for t in (b'ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/', hashlib.sha256(b'x').hexdigest().encode(), b'_ZNSt7__cxx1112basic_stringIcSt11char_traitsIcESaIcEE9_M_createERmm'))
        print('selftest', 'FAILED' if bad else 'ok', f'- {got} of 1000 planted hashes flagged'); sys.exit(bad)
    if len(sys.argv) != 3: sys.exit(__doc__)
    try: ok, found = new(*sys.argv[1:])
    except (subprocess.CalledProcessError, OSError) as e: print('could not unpack:', e); sys.exit(2)  # 1 would read as "some added"
    if not ok: print('no compiled files to compare'); sys.exit(2)
    print(len(found), 'new odd text(s)'); [print(' ', t[:120]) for t in found]; sys.exit(bool(found))

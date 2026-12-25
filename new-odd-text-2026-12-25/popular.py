"""newtext.py on the most installed packages (popcon by_inst) that differ between Debian 13 and unstable today."""
import lzma, random, re, os, hashlib, json, urllib.request as u, newtext
from concurrent.futures import ThreadPoolExecutor as T
R = 'https://deb.debian.org/debian/'; D = 'newtext-pairs/'; os.makedirs(D, exist_ok=True)
def idx(s):
    t = lzma.decompress(u.urlopen(R + f'dists/{s}/main/binary-amd64/Packages.xz', timeout=30).read()).decode()
    return {p['Package']: p for p in (dict(re.findall(r'^(Package|Version|Architecture|Filename|Size|SHA256): (.*)$', b, re.M)) for b in t.split('\n\n') if b.strip())}
a, b = idx('trixie'), idx('sid')
up = lambda v: re.sub(r'\+b\d+$', '', v)
C = sorted(n for n in a if n in b and n != 'anacron' and up(a[n]['Version']) != up(b[n]['Version']) and a[n]['Architecture'] == b[n]['Architecture'] == 'amd64' and int(a[n]['Size']) < 3000000 and int(b[n]['Size']) < 3000000 and not n.endswith(('-dev', '-dbg')))
P = [l.split()[1] for l in u.urlopen(u.Request('https://popcon.debian.org/by_inst', headers={'User-Agent': 'curl/8'}), timeout=60).read().decode('latin1').splitlines() if l[:1].isdigit()]; ok_ = set(C); S = [n for n in P if n in ok_][:600]; print(len(S), S[:8], flush=True)
def get(p, s):
    x = u.urlopen(R + p['Filename'], timeout=15).read(); assert hashlib.sha256(x).hexdigest() == p['SHA256']
    f = f"{D}{p['Package']}_{s}.deb"; open(f, 'wb').write(x); return f
def one(n):
    try: k, t = newtext.new(get(a[n], 'old'), get(b[n], 'new')); return n, bool(k), t
    except Exception as e: return n, None, [str(e)[:80]]
r = list(T(12).map(one, S)); json.dump(r, open('popular.json', 'w'), indent=0)
ok = [x for x in r if x[1]]; hit = [x for x in ok if x[2]]
print(len(C), 'candidates;', sum(x[1] is None for x in r), 'failed;', len(ok), 'pairs with compiled files;', len(hit), 'flagged')
for n, _, t in hit: print(n, len(t), t[0][:90])

"""Not in the plan, written after the result: the same test with day-1 views AND length held fixed. python3 with_length.py data.csv"""
import random, sys
import check as c
rows, _ = c.load(sys.argv[1]); share, later, first, length = ([t[i] for t in rows] for i in (2, 3, 1, 4))

def test(x, y, held, perms=c.PERMS):
    x, y, B = c.ranks(x), c.ranks(y), []
    for z in map(c.ranks, held):
        for b in B: z = c.resid(z, b)
        B.append(z)
    for b in B: x, y = c.resid(x, b), c.resid(y, b)
    r = c.corr(x, y); rnd = random.Random(c.SEED); s = list(y); hits = 0
    for _ in range(perms): rnd.shuffle(s); hits += abs(c.corr(x, s)) >= abs(r) - 1e-12
    return r, (hits + 1) / (perms + 1)

print("share and later views, day-1 views held fixed (must match check.py): %+.3f, p = %.4f" % test(share, later, [first]))
print("share and later views, day-1 views and length held fixed: %+.3f, p = %.4f" % test(share, later, [first, length]))
print("length and later views, day-1 views and share held fixed: %+.3f, p = %.4f" % test(length, later, [first, share]))
print("length and share, nothing held fixed: %+.3f" % c.corr(c.ranks(length), c.ranks(share)))
h = sorted(rows, key=lambda t: t[4]); mid = lambda v: sorted(v)[len(v) // 2]
for k in (h[:len(h) // 2], h[len(h) // 2:]): print(f"{len(k)} videos of {k[0][4]:.0f} to {k[-1][4]:.0f} s: middle share {mid([t[2] for t in k]):.0f}%, middle views on days 2 to 7 {mid([t[3] for t in k])}")

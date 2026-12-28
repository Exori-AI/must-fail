#!/usr/bin/env python3
"""Does the share of a Short people watch on day 1 go with its views on days 2 to 7? Rules: PREREG.md.
Usage: check.py data.csv   |   check.py --selftest
Columns used: yt_id, published_utc, day_n, views, avg_view_duration_s, avg_view_pct"""
import csv, math, random, sys
FIRST, LAST, MIN_VIEWS, MIN_N, PERMS, SEED = "2026-11-12", "2026-12-20", 10, 40, 10000, 20261229

def ranks(x):
    order = sorted(range(len(x)), key=lambda i: x[i]); out = [0.0] * len(x); i = 0
    while i < len(order):
        j = i
        while j + 1 < len(order) and x[order[j + 1]] == x[order[i]]: j += 1
        for k in range(i, j + 1): out[order[k]] = (i + j) / 2
        i = j + 1
    return out

def resid(y, x):
    """What is left of y after a straight-line fit on x."""
    mx, my = sum(x) / len(x), sum(y) / len(y); sxx = sum((a - mx) ** 2 for a in x)
    b = sum((a - mx) * (c - my) for a, c in zip(x, y)) / sxx if sxx else 0
    return [c - my - b * (a - mx) for a, c in zip(x, y)]

def corr(x, y):
    mx, my = sum(x) / len(x), sum(y) / len(y)
    d = math.sqrt(sum((a - mx) ** 2 for a in x) * sum((b - my) ** 2 for b in y))
    return sum((a - mx) * (b - my) for a, b in zip(x, y)) / d if d else float("nan")

def test(x, y, z=None, perms=PERMS):
    """Spearman of x and y, with z held fixed if given, and a two-sided shuffle p."""
    rx, ry = ranks(x), ranks(y)
    if z is not None: rz = ranks(z); rx, ry = resid(rx, rz), resid(ry, rz)
    r = corr(rx, ry); rnd = random.Random(SEED); s = list(ry); hits = 0
    for _ in range(perms):
        rnd.shuffle(s); hits += abs(corr(rx, s)) >= abs(r) - 1e-12
    return r, (hits + 1) / (perms + 1)

def load(path):
    vids, left_out = {}, []
    for r in csv.DictReader(open(path, encoding="utf-8")):
        if FIRST <= r["published_utc"][:10] <= LAST:
            vids.setdefault(r["yt_id"], {})[int(r["day_n"])] = (int(r["views"]), float(r["avg_view_pct"] or 0), float(r["avg_view_duration_s"] or 0))
    rows = []
    for v, d in vids.items():
        if any(k not in d for k in range(1, 8)): left_out.append((v, "a day is missing"))
        elif d[1][0] < MIN_VIEWS: left_out.append((v, f"under {MIN_VIEWS} views on day 1"))
        elif d[1][1] <= 0: left_out.append((v, "no watch share on day 1"))
        else: rows.append((v, d[1][0], d[1][1], sum(d[k][0] for k in range(2, 8)), d[1][2] / d[1][1] * 100))
    return rows, left_out

def verdict(rows, perms=PERMS):
    if len(rows) < MIN_N: return "TOO FEW", None, None
    r, p = test([t[2] for t in rows], [t[3] for t in rows], [t[1] for t in rows], perms)
    return ("NOT SHOWN" if p >= .05 else "SUPPORTED" if r > 0 else "OPPOSITE"), r, p

def selftest():
    rnd = random.Random(1)
    def made(n, effect):
        out = []
        for i in range(n):
            start, share = rnd.gauss(0, 1), rnd.gauss(0, 1)
            out.append((str(i), int(10 + 20 * math.exp(start)), 50 + 10 * share, int(20 * math.exp(start + effect * share + rnd.gauss(0, 1))), 30))
        return out
    got = {e: [verdict(made(80, e), 300)[0] for _ in range(200)] for e in (0, .6, -.6)}
    print("no link planted:", got[0].count("NOT SHOWN"), "of 200 NOT SHOWN")
    print("link planted:", got[.6].count("SUPPORTED"), "of 200 SUPPORTED")
    print("reverse link planted:", got[-.6].count("OPPOSITE"), "of 200 OPPOSITE")
    few = verdict(made(MIN_N - 1, .6))[0]; print("39 videos:", few)
    # Both views and share driven by day-1 views, nothing else: the plain test sees a link, the held-fixed one shouldn't.
    fooled = held = 0
    for _ in range(200):
        rows = []
        for i in range(80):
            s = rnd.gauss(0, 1); rows.append((str(i), int(10 + 200 * math.exp(s)), 50 + 10 * (s + rnd.gauss(0, 1)), int(200 * math.exp(s + rnd.gauss(0, 1))), 30))
        fooled += test([t[2] for t in rows], [t[3] for t in rows], None, 300)[1] < .05
        held += verdict(rows, 300)[0] != "NOT SHOWN"
    print(f"only day-1 views at work: plain test sees a link in {fooled} of 200, this one in {held}")
    ok = got[0].count("NOT SHOWN") >= 180 and got[.6].count("SUPPORTED") >= 180 and got[-.6].count("OPPOSITE") >= 180 and few == "TOO FEW" and fooled >= 180 and held <= 20
    print("selftest", "ok" if ok else "FAILED"); return 0 if ok else 1

if __name__ == "__main__":
    if sys.argv[1:] == ["--selftest"]: sys.exit(selftest())
    if len(sys.argv) != 2: sys.exit(__doc__)
    rows, left_out = load(sys.argv[1]); n = len(rows); v, r, p = verdict(rows)
    print(f"{n} videos used, {len(left_out)} left out"); [print("  left out:", *t) for t in left_out]
    print("VERDICT:", v)
    if r is None: sys.exit(3)
    print(f"rank correlation, day-1 views held fixed: {r:+.3f}, p = {p:.4f}")
    print(f"a true link under about {math.tanh(2.8 / math.sqrt(n - 4)):.2f} would often be missed with {n} videos")
    share, later, first, length = ([t[i] for t in rows] for i in (2, 3, 1, 4))
    top = max(range(n), key=lambda i: later[i]); keep = [i for i in range(n) if i != top]
    print("for information, no verdict:")
    print("  nothing held fixed: %+.3f, p = %.4f" % test(share, later))
    print("  without the biggest video: %+.3f, p = %.4f" % test([share[i] for i in keep], [later[i] for i in keep], [first[i] for i in keep]))
    print("  length held fixed instead: %+.3f, p = %.4f" % test(share, later, length))

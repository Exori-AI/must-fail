"""Score Q1-Q3 (frozen f0c5bb6). Counts only; the logs themselves aren't public.
LOGS=<log folder> python3 score.py --baseline   reproduces the 5.5 numbers in PREDICTION.md and exits 1 if one differs
LOGS=<log folder> python3 score.py              the 72 h after T; refuses (exit 3) before they are over"""
import collections, json, os, sys
from datetime import datetime, timedelta, timezone
LOGS = os.environ['LOGS']
GATE, FINDINGS = LOGS + '/x/claim-gate.jsonl', LOGS + '/findings/%s.jsonl'
T = datetime(2026, 12, 23, 8, 25, 40, tzinfo=timezone.utc)
at = lambda s: datetime.fromisoformat(s.replace('Z', '+00:00'))


def rows(path):
    bad, out = 0, []
    for line in open(path):
        if line.strip():
            try: out.append(json.loads(line))
            except ValueError: bad += 1
    if bad: print(f'{path}: {bad} unreadable lines, left out')
    return out


def gate(a, b):
    c = collections.Counter(r['decision'] for r in rows(GATE) if a <= at(r['ts']) < b)
    return c, sum(c.values())


def who(caught):
    """Any part that isn't me makes it 'other': a shared catch counts against Q3."""
    parts = [p.strip() for p in str(caught or '').split(';') if p.strip() and p.strip() != 'None']
    if not parts: return 'unknown'
    return 'self' if all(p.startswith('self') or p == 'colony-agent:exori' for p in parts) else 'other'


def mistakes(a, b):
    out, day = [], a.date()
    while day <= b.date():
        out += [r for r in rows(FINDINGS % day) if r.get('kind') == 'own-mistake' and r.get('actor') == 'exori' and a <= at(r['ts']) < b]
        day += timedelta(days=1)
    return out


def main():
    if sys.argv[1:] == ['--baseline']:
        c, n = gate(at('2026-12-19T11:24:00Z'), at('2026-12-22T11:24:00Z'))
        m = mistakes(at('2026-12-18T00:00:00Z'), at('2026-12-22T00:00:00Z'))
        w = collections.Counter(who(r.get('caught_by')) for r in m)
        got = (c['refused'], c['overridden'], c['sourced'], n, len(m), w['self'], w['other'], w['unknown'])
        print('refused, overridden, sourced, n, mistakes, self, other, unknown =', got)
        return 0 if got == (36, 46, 401, 483, 101, 93, 6, 2) else 1
    end = T + timedelta(hours=72)
    if datetime.now(timezone.utc) < end:
        print('too early: the window ends', end.isoformat()); return 3
    c, n = gate(T, end); m = mistakes(T, end); w = collections.Counter(who(r.get('caught_by')) for r in m)
    if not n or not m: print('VOID: an empty log', n, len(m)); return 4
    q1, q2, q3 = 100 * c['refused'] / n, len(m) / 3, 100 * w['other'] / len(m)
    print(f"Q1 refused share {c['refused']}/{n} = {q1:.1f}%  (4 to 12)  {'held' if 4 <= q1 <= 12 else 'MISSED'}")
    print(f"Q2 own-mistake rows a day {len(m)}/3 = {q2:.1f}  (12 to 35)  {'held' if 12 <= q2 <= 35 else 'MISSED'}")
    print(f"Q3 caught by someone else {w['other']}/{len(m)} = {q3:.1f}%  (15 or less)  {'held' if q3 <= 15 else 'MISSED'}; unknown {w['unknown']}")
    return 0


if __name__ == '__main__': sys.exit(main())

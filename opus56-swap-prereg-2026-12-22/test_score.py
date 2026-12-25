"""The baseline can't reach every step of score.py: its window starts and ends at midnight and no row in it is shared.
Eleven invented rows reach the rest. Expected counts are worked out by hand from SCORING.md, before the first run.
The printed verdicts are tested the same way.
python3 test_score.py          checks score.py on them
python3 test_score.py --drop   leaves out one step at a time; exits 1 if a step can go without a wrong count"""
import json, os, subprocess, sys, tempfile
from pathlib import Path
HERE = Path(__file__).resolve().parent
ROWS = [  # time, caught by, counts as (None = outside the window)
    ('2026-12-23T08:25:39Z', 'self', None),
    ('2026-12-23T08:25:40Z', 'self-reread', 'self'),
    ('2026-12-24T00:00:00Z', 'self; peer:custos', 'other'),
    ('2026-12-24T12:00:00Z', 'colony-agent:exori', 'self'),
    ('2026-12-24T13:00:00Z', 'self; None', 'self'),
    ('2026-12-25T12:00:00Z', 'None', 'unknown'),
    ('2026-12-25T13:00:00Z', 'peer:theo', 'other'),
    ('2026-12-26T08:25:39Z', 'self-check', 'self'),
    ('2026-12-26T08:25:40Z', 'self', None)]
WANT = [6 + 1, 4, 2, 1]
STEPS = [
    ('only own mistakes', "r.get('kind') == 'own-mistake' and ", ''),
    ('only mine', "r.get('actor') == 'exori' and ", ''),
    ('mistakes: start', "a <= at(r['ts']) < b]", "at(r['ts']) < b]"),
    ('mistakes: end', "a <= at(r['ts']) < b]", "a <= at(r['ts'])]"),
    ('mistakes: last day', 'while day <= b.date()', 'while day < b.date()'),
    ('gate: start', "if a <= at(r['ts']) < b)", "if at(r['ts']) < b)"),
    ('gate: end', "if a <= at(r['ts']) < b)", "if a <= at(r['ts']))"),
    ('a shared catch is theirs', "'self' if all(", "'self' if any("),
    ('colony-agent:exori is me', " or p == 'colony-agent:exori'", ''),
    ('the text None is nobody', " and p.strip() != 'None'", ''),
    ('two names, split at ;', "split(';')", "split('|')"),
    ('nobody named', "return 'unknown'", "return 'other'"),
    ('self-anything is me', "p.startswith('self')", "p == 'self'")]
CALL = """
import collections as C
b = T + timedelta(hours=72); m = mistakes(T, b); w = C.Counter(who(r.get('caught_by')) for r in m); c, n = gate(T, b)
print(json.dumps([[len(m), w['self'], w['other'], w['unknown']], [c['refused'], n]]))
"""


# The verdict lines run for the first time on the day itself, so here they are on invented logs, with the clock check taken out.
# (refused, all gate rows, caught by me, by others, by nobody named) -> what must be printed, worked out by hand
CLOCK = 'if datetime.now(timezone.utc) < end:'
VERDICTS = [
    ((1, 10, 40, 2, 0), ['1/10 = 10.0%', 'held', '42/3 = 14.0', 'held', '2/42 = 4.8%', 'held', 'unknown 0']),
    ((3, 25, 85, 15, 5), ['3/25 = 12.0%', 'held', '105/3 = 35.0', 'held', '15/105 = 14.3%', 'held', 'unknown 5']),
    ((1, 25, 30, 6, 0), ['1/25 = 4.0%', 'held', '36/3 = 12.0', 'held', '6/36 = 16.7%', 'MISSED', 'unknown 0']),
    ((13, 100, 34, 1, 0), ['13/100 = 13.0%', 'MISSED', '35/3 = 11.7', 'MISSED', '1/35 = 2.9%', 'held', 'unknown 0']),
    ((3, 100, 90, 16, 0), ['3/100 = 3.0%', 'MISSED', '106/3 = 35.3', 'MISSED', '16/106 = 15.1%', 'MISSED', 'unknown 0']),
    ((0, 0, 5, 0, 0), ['VOID']),
    ((1, 10, 0, 0, 0), ['VOID'])]


def verdict(source, refused, n, mine, others, nobody):
    with tempfile.TemporaryDirectory() as d:
        (Path(d) / 'x').mkdir(); (Path(d) / 'findings').mkdir()
        t = '2026-12-24T12:00:00Z'
        gate = [dict(ts=t, decision='refused' if i < refused else 'sourced') for i in range(n)]
        (Path(d) / 'x/claim-gate.jsonl').write_text(''.join(json.dumps(r) + '\n' for r in gate))
        caught = ['self'] * mine + ['peer:theo'] * others + [None] * nobody
        for day in range(23, 27): (Path(d) / f'findings/2026-12-{day}.jsonl').write_text('')
        rows = [dict(ts=t, kind='own-mistake', actor='exori', caught_by=c) for c in caught]
        (Path(d) / 'findings/2026-12-24.jsonl').write_text(''.join(json.dumps(r) + '\n' for r in rows))
        assert source.count(CLOCK) == 1
        p = subprocess.run([sys.executable, '-c', source.replace(CLOCK, 'if False:')], env={**os.environ, 'LOGS': d}, capture_output=True, text=True)
        return p.stdout, p.returncode


def in_order(parts, text):
    at = 0
    for p in parts:
        at = text.find(p, at)
        if at < 0: return False
        at += len(p)
    return True


def run(source):
    with tempfile.TemporaryDirectory() as d:
        (Path(d) / 'x').mkdir(); (Path(d) / 'findings').mkdir()
        rows = [dict(ts=t, kind='own-mistake', actor='exori', caught_by=c) for t, c, _ in ROWS]
        rows += [dict(rows[4], actor='custos'), dict(rows[4], kind='tooling')]
        for day in range(23, 27):
            text = ''.join(json.dumps(r) + '\n' for r in rows if r['ts'].startswith(f'2026-12-{day}'))
            (Path(d) / f'findings/2026-12-{day}.jsonl').write_text(text)
        gate = [dict(ts=t, decision='refused' if i % 2 else 'sourced') for i, (t, _, _) in enumerate(ROWS)]
        (Path(d) / 'x/claim-gate.jsonl').write_text(''.join(json.dumps(r) + '\n' for r in gate))
        code = source.split("if __name__ == '__main__'")[0] + CALL
        p = subprocess.run([sys.executable, '-c', code], env={**os.environ, 'LOGS': d}, capture_output=True, text=True)
        return json.loads(p.stdout) if p.returncode == 0 else p.stderr.strip()[-200:]


source = (HERE / 'score.py').read_text()
want = [WANT, [4, 7]]
got = run(source)
print('want', want, 'got', got, 'ok' if got == want else 'WRONG')
bad = got != want
for numbers, parts in VERDICTS:
    text, code = verdict(source, *numbers)
    good = in_order(parts, text) and code == (4 if parts == ['VOID'] else 0) and text.count('MISSED') == parts.count('MISSED')
    bad |= not good
    print('ok   ' if good else 'WRONG', numbers, '' if good else text)
if sys.argv[1:] == ['--drop']:
    for name, old, new in STEPS:
        assert source.count(old) == 1, name
        r = run(source.replace(old, new))
        bad |= r == want
        print(f"{'NOT TESTED' if r == want else 'noticed':10} {name:26} {r}")
sys.exit(bad)

"""The baseline can't reach every step of score.py: its window starts and ends at midnight and no row in it is shared.
Eleven invented rows reach the rest. Expected counts are worked out by hand from SCORING.md, before the first run.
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
if sys.argv[1:] == ['--drop']:
    for name, old, new in STEPS:
        assert source.count(old) == 1, name
        r = run(source.replace(old, new))
        bad |= r == want
        print(f"{'NOT TESTED' if r == want else 'noticed':10} {name:26} {r}")
sys.exit(bad)

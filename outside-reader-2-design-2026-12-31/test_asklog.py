#!/usr/bin/env python3
"""python3 test_asklog.py: made-up rounds, each with the exit code DESIGN.md asks for."""
import datetime
import asklog

ORDER = list('abcdefgh')


def ask(p, who, day, due=None):
    return {'event': 'ask', 'place': p, 'name': who, 'at': f'2027-01-{day:02}T00:00Z', 'due': f'2027-01-{due or day + 5:02}T00:00Z'}


def ans(p, who, day, complete=True):
    return {'event': 'answer', 'place': p, 'name': who, 'at': f'2027-01-{day:02}T00:00Z', 'complete': complete}


def no(p, who, day):
    return {'event': 'decline', 'place': p, 'name': who, 'at': f'2027-01-{day:02}T00:00Z'}


def un(p, who, at):
    return {'event': 'undelivered', 'place': p, 'name': who, 'at': f'2027-01-{at}Z'}


THREE = [ask(1, 'a', 1), ask(2, 'b', 1), ask(3, 'c', 1)]
CASES = [
    ('all three answer', THREE + [ans(1, 'a', 2), ans(2, 'b', 3), ans(3, 'c', 4)], ORDER, 0, 'complete 3'),
    ('two answer, one no-show and the list is empty', THREE + [ans(1, 'a', 2), ans(2, 'b', 3)], list('abc'), 0, 'c (no answer)'),
    ('two complete, one partial: the partial is printed', THREE + [ans(1, 'a', 2), ans(2, 'b', 3), ans(3, 'c', 4, False)], ORDER, 0, 'c (partial)'),
    ('one complete, two partial', THREE + [ans(1, 'a', 2), ans(2, 'b', 3, False), ans(3, 'c', 4, False)], ORDER, 3, 'NO OUTSIDE VERDICT'),
    ('a no is replaced', THREE + [no(1, 'a', 2), ask(1, 'd', 2), ans(2, 'b', 3), ans(1, 'd', 4), ans(3, 'c', 4)], ORDER, 0, 'a (declined), then d (complete)'),
    ('the cap stops two places', THREE + [no(1, 'a', 2), ask(1, 'd', 2), no(2, 'b', 3), ask(2, 'e', 3), ans(3, 'c', 4), no(1, 'd', 4), no(2, 'e', 4)], ORDER, 3, 'cap: [1, 2]'),
    ('nobody ever answers', THREE, list('abc'), 3, 'complete 0'),
    ('late answer does not count', THREE + [ans(1, 'a', 2), ans(2, 'b', 9), ans(3, 'c', 9)], list('abc'), 3, 'b (late)'),
    ('no-show, a name is left: ask them', THREE + [ans(1, 'a', 2), ans(2, 'b', 3)], ORDER, 2, 'STILL OPEN: place [3]'),
    ('nothing asked yet', [], ORDER, 2, 'nobody asked yet'),
    ('complete missing means partial', [{k: v for k, v in e.items() if k != 'complete'} for e in THREE + [ans(1, 'a', 2), ans(2, 'b', 2), ans(3, 'c', 2)]], ORDER, 3, 'a (partial)'),
    ('skipping a name', [ask(1, 'b', 1)], ORDER, 4, 'next on the list was a'),
    ('a name from outside the list', [ask(1, 'z', 1)], ORDER, 4, 'not on the list'),
    ('asking the same person twice', [ask(1, 'a', 1), ask(2, 'a', 2)], ORDER, 4, 'asked before'),
    ('replacing someone who still had time', [ask(1, 'a', 1), ask(1, 'b', 3)], ORDER, 4, 'still had time'),
    ('a second replacement', [ask(1, 'a', 1), no(1, 'a', 2), ask(1, 'b', 2), no(1, 'b', 3), ask(1, 'c', 3)], ORDER, 4, 'used its one replacement'),
    ('replacing a partial answer', [ask(1, 'a', 1), ans(1, 'a', 2, False), ask(1, 'b', 3)], ORDER, 4, 'already had an answer'),
    ('no due date', [{'event': 'ask', 'place': 1, 'name': 'a', 'at': '2027-01-01T00:00Z'}], ORDER, 4, 'unreadable'),
    ('an answer nobody asked for', [ans(1, 'a', 2)], ORDER, 4, 'never asked'),
    ('lines out of order', [ask(1, 'a', 3), ask(2, 'b', 1)], ORDER, 4, 'earlier than the line before'),
    ('a fourth place', THREE + [ask(4, 'd', 1)], ORDER, 4, 'no place 4'),
    # added after breaking asklog.py on purpose: 9 of 37 small breaks had got past the cases above
    ('an event from the future', [ask(1, 'a', 11)], ORDER, 4, 'in the future'),
    ('an event right now is fine', [ask(1, 'a', 10)], ORDER, 2, 'a (waiting)'),
    ('due the moment it was asked', [ask(1, 'a', 1, 1)], ORDER, 4, 'due before'),
    ('replaced at the very due time', [ask(1, 'a', 1), ask(1, 'b', 6)], ORDER, 4, 'still had time'),
    ('two outcomes for one reader', [ask(1, 'a', 1), no(1, 'a', 2), ans(1, 'a', 3)], ORDER, 4, 'already has an outcome'),
    ('answered at the very due time', [ask(1, 'a', 1), ans(1, 'a', 6)], ORDER, 2, 'a (complete)'),
    ('an event nobody defined', [{'event': 'reminder', 'place': 1, 'name': 'a', 'at': '2027-01-01T00:00Z'}], ORDER, 4, 'unknown event'),
    # a request that can't be delivered (2027-01-01)
    ('not delivered: the replacement is still there', [ask(1, 'a', 1), un(1, 'a', '01T01:00'), ask(1, 'b', 2), no(1, 'b', 3), ask(1, 'c', 3), ans(1, 'c', 4)], ORDER, 2, 'asked 2, not delivered 1, complete 1, replacements 1,'),
    ('not delivered does not lift the cap', [ask(1, 'a', 1), un(1, 'a', '01T01:00'), ask(1, 'b', 2), no(1, 'b', 3), ask(1, 'c', 3), no(1, 'c', 4), ask(1, 'd', 4)], ORDER, 4, 'used its one replacement'),
    ('not delivered and the list is empty', THREE + [un(3, 'c', '01T01:00'), ans(1, 'a', 2)], list('abc'), 3, 'c (undelivered)'),
    ('not delivered, a name is left: ask them', THREE + [un(3, 'c', '01T01:00'), ans(1, 'a', 2), ans(2, 'b', 2)], ORDER, 2, 'STILL OPEN: place [3]'),
    ('a replacement not delivered leaves the place open', THREE + [ans(1, 'a', 2), ans(2, 'b', 2), no(3, 'c', 2), ask(3, 'd', 2), un(3, 'd', '02T01:00')], ORDER, 2, 'replacements 0,'),
    ('a silence called not delivered', [ask(1, 'a', 1), un(1, 'a', '02T00:01')], ORDER, 4, 'more than a day after'),
    ('not delivered, exactly a day later', [ask(1, 'a', 1), un(1, 'a', '02T00:00')], ORDER, 2, 'a (undelivered)'),
    ('not delivered after they answered', [ask(1, 'a', 1), ans(1, 'a', 1), un(1, 'a', '01T02:00')], ORDER, 4, 'already has an outcome'),
    ('due right now is still waiting', [ask(1, 'a', 5, 10)], ORDER, 2, 'a (waiting)'),
]
good = 0
for name, events, order, code, words in CASES:
    lines, got = asklog.report(order, events, asklog.t('2027-01-10T00:00Z'))
    ok = got == code and words in '\n'.join(lines)
    good += ok
    print('PASS' if ok else 'FAIL', name, '' if ok else (got, lines))
print(f'{good}/{len(CASES)} pass')
raise SystemExit(good != len(CASES))

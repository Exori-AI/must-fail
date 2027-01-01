#!/usr/bin/env python3
"""Who was asked, who answered, who was replaced, and may there be a verdict? Rules in DESIGN.md.
usage: asklog.py order.txt asks.jsonl [now, as 2027-01-31T00:00Z]
order.txt: one name per line, fixed before the first request. asks.jsonl, one event per line, oldest first:
  {"event":"ask","place":1,"name":"a","at":"...","due":"..."}
  {"event":"answer","place":1,"name":"a","at":"...","complete":true}
  {"event":"decline","place":1,"name":"a","at":"..."}
  {"event":"undelivered","place":1,"name":"a","at":"..."}   the request never reached them; within a day of the ask
exit 0: enough readers for a verdict. 2: still open. 3: finished, no outside verdict. 4: a rule was broken or a line can't be read."""
import datetime, json, sys

PLACES, NEEDED, PER_PLACE = 3, 2, 2  # three readers, two complete answers for a verdict, one replacement per place
DAY = datetime.timedelta(days=1)


def reached(seat):
    return [a for a in seat if a['got'] != 'undelivered']


def t(s):
    return datetime.datetime.strptime(s, '%Y-%m-%dT%H:%MZ')


def judge(order, events, now):
    """(broken rules, places, last event). places: {number: [ask, ...]}, each ask with its outcome in 'got'."""
    bad, places, asked, last = [], {}, [], None
    for n, e in enumerate(events, 1):
        try:
            kind, p, who, at = e['event'], e['place'], e['name'], t(e['at'])
            due = t(e['due']) if kind == 'ask' else None
        except (KeyError, TypeError, ValueError) as x:
            bad.append(f'line {n}: unreadable ({type(x).__name__}: {x})')
            continue
        if last and at < last:
            bad.append(f'line {n}: earlier than the line before it')
        if at > now:
            bad.append(f'line {n}: in the future')
        last = at
        seat = places.setdefault(p, [])
        if kind == 'ask':
            if p not in range(1, PLACES + 1):
                bad.append(f'line {n}: there is no place {p}')
            if due <= at:
                bad.append(f'line {n}: due before or when it was asked')
            if who in asked:
                bad.append(f'line {n}: {who} was asked before; no reminders, no second place')
            elif who not in order:
                bad.append(f'line {n}: {who} is not on the list')
            elif who != order[len(asked)]:
                bad.append(f'line {n}: next on the list was {order[len(asked)]}, not {who}')
            if seat and seat[-1]['got'] is None and at <= seat[-1]['due']:
                bad.append(f'line {n}: {seat[-1]["name"]} still had time for place {p}')
            if seat and seat[-1]['got'] in ('complete', 'partial'):
                bad.append(f'line {n}: place {p} already had an answer')
            if len(reached(seat)) >= PER_PLACE:
                bad.append(f'line {n}: place {p} has used its one replacement')
            asked.append(who)
            seat.append({'name': who, 'at': at, 'due': due, 'got': None})
        elif kind in ('answer', 'decline', 'undelivered'):
            a = next((a for a in seat if a['name'] == who), None)
            if a is None:
                bad.append(f'line {n}: {who} was never asked for place {p}')
            elif a['got'] is not None:
                bad.append(f'line {n}: {who} already has an outcome')
            elif kind == 'decline':
                a['got'] = 'declined'
            elif kind == 'undelivered':
                a['got'] = 'undelivered'
                if at > a['at'] + DAY:
                    bad.append(f'line {n}: undelivered, but written down more than a day after the ask')
            elif at > a['due']:
                a['got'] = 'late'
            else:
                a['got'] = 'complete' if e.get('complete') is True else 'partial'
        else:
            bad.append(f'line {n}: unknown event {kind!r}')
    for seat in places.values():
        for a in seat:
            if a['got'] is None:
                a['got'] = 'waiting' if now <= a['due'] else 'no answer'
    return bad, places


def report(order, events, now):
    bad, places = judge(order, events, now)
    out, n, open_places, capped, replaced = [], 0, [], [], 0
    left = len(order) - sum(len(s) for s in places.values())
    for p in range(1, PLACES + 1):
        seat = places.get(p, [])
        replaced += max(0, len(reached(seat)) - 1)
        out.append(f'place {p}: ' + (', then '.join(f"{a['name']} ({a['got']})" for a in seat) or 'nobody asked yet'))
        end = seat[-1]['got'] if seat else None
        if end == 'complete':
            n += 1
        elif end == 'waiting':
            open_places.append(p)
        elif end != 'partial':  # a partial answer keeps its place: it is printed, not counted, not replaced
            if len(reached(seat)) >= PER_PLACE:
                capped.append(p)
            elif left > 0:
                open_places.append(p)
    out.append(f'asked {sum(len(reached(s)) for s in places.values())}, not delivered {sum(len(s) - len(reached(s)) for s in places.values())}, complete {n}, replacements {replaced}, '
               f'stopped by the one-per-place cap: {capped or "none"}, names left on the list: {max(left, 0)}')
    if bad:
        return out + ['RULE BROKEN: ' + b for b in bad], 4
    if open_places:
        return out + [f'STILL OPEN: place {open_places}. My own labels stay closed.'], 2
    if n < NEEDED:
        return out + [f'NO OUTSIDE VERDICT: {n} complete, {NEEDED} needed. The round stays in the count.'], 3
    return out + [f'VERDICT POSSIBLE: {n} complete. Print where the readers differ before any other labels.'], 0


if __name__ == '__main__':
    if len(sys.argv) not in (3, 4):
        sys.exit(__doc__)
    try:
        names = [x.strip() for x in open(sys.argv[1]) if x.strip()]
        rows = [json.loads(x) for x in open(sys.argv[2]) if x.strip()]
        clock = t(sys.argv[3]) if len(sys.argv) == 4 else datetime.datetime.now(datetime.timezone.utc).replace(tzinfo=None)
    except (OSError, ValueError) as x:
        print(f'UNREADABLE: {x}')
        sys.exit(4)
    lines, code = report(names, rows, clock)
    print('\n'.join(lines))
    sys.exit(code)

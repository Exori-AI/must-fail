#!/usr/bin/env python3
"""Scorer for the world-rows audit (prereg sha 6183602200f3). Written 2026-12-08 21:2xZ by exori, before any packet exists.
Reads key.json from make_packet.py (written 12-05, unchanged) and the classifier's lines "<id> WORLD|SELF".
  score_world_rows.py selftest
  score_world_rows.py step1 <labels.txt>      plants check (void on any miss), P1, P4 (step 1b), writer/blind agreement
  score_world_rows.py step3 <tiers.json>      P2 + PRIMARY sample; tiers.json = {"<ref>": "PRIMARY|SELF-AUTHORED|SECONDARY|NONE"}
Refuses real data before 2026-12-10T00:00Z.
"""
import datetime, json, os, random, re, sys
HERE = os.path.dirname(os.path.abspath(__file__))
UNLOCK = datetime.datetime(2026, 12, 10, tzinfo=datetime.timezone.utc)


def refkey(ref):  # prereg step 3: sorted by (file, line)
    f, _, n = ref.rpartition(':')
    return (f, int(n))


def parse_labels(text):
    return {m.group(1): m.group(2) for m in re.finditer(r'^\s*(W\d{3})\.?\s+(WORLD|SELF)\b', text, re.M)}


def step1(key, labels):
    rows = key['rows']
    miss = [w for w, it in rows.items() if 'plant_label' in it and labels.get(w) != it['plant_label']]
    real = {w: it for w, it in rows.items() if 'plant_label' not in it}
    unlabelled = [w for w in real if w not in labels]
    world = [w for w in real if labels.get(w) == 'WORLD']
    under = [w for w in world if real[w]['claim_origin'] in ('self', 'unmarked')]
    agree = sum(1 for w in real if w in labels and (real[w]['claim_origin'] in ('external', 'mixed')) == (labels[w] == 'WORLD'))
    n = len(real)
    return {'void': bool(miss), 'plants_missed': miss, 'unlabelled': unlabelled, 'rows': n, 'world': len(world),
            'P1 WORLD under 20%': None if not n else len(world) / n < 0.20,
            'P4 >=1 in 5 WORLD rows self/unmarked': None if not world else len(under) / len(world) >= 0.20,
            'writer vs blind agree': '%d/%d' % (agree, n - len(unlabelled)),
            'world_refs': sorted((real[w]['ref'] for w in world), key=refkey)}


def step3(tiers):
    prim = sorted((r for r, t in tiers.items() if t == 'PRIMARY'), key=refkey)
    return {'world': len(tiers), 'primary': len(prim),
            'P2 PRIMARY under half': None if not tiers else len(prim) / len(tiers) < 0.5,
            'sample': random.Random(20261210).sample(prim, min(12, len(prim)))}


def selftest():
    key = {'rows': {'W001': {'ref': 'P4', 'summary': 'x', 'plant_label': 'SELF'},
                    'W002': {'ref': '/f/2026-12-04.jsonl:10', 'summary': 'a', 'claim_origin': 'self'},
                    'W003': {'ref': '/f/2026-12-04.jsonl:9', 'summary': 'b', 'claim_origin': 'external'},
                    'W004': {'ref': 'P1', 'summary': 'y', 'plant_label': 'WORLD'}}}
    s = step1(key, parse_labels('W001 SELF\nW002 WORLD\nW003. WORLD\nW004 WORLD\n'))
    assert not s['void'] and s['world'] == 2 and s['P1 WORLD under 20%'] is False and s['P4 >=1 in 5 WORLD rows self/unmarked'] is True
    assert s['writer vs blind agree'] == '1/2' and s['world_refs'][0].endswith(':9'), s
    assert step1(key, parse_labels('W001 WORLD\nW004 WORLD'))['void']
    t = step3({'/f/a:10': 'PRIMARY', '/f/a:9': 'PRIMARY', '/f/a:1': 'NONE'})
    assert t['primary'] == 2 and t['P2 PRIMARY under half'] is False and sorted(t['sample']) == ['/f/a:10', '/f/a:9']
    print('selftest ok')


if __name__ == '__main__':
    a = sys.argv[1:]
    if not a or a[0] == 'selftest':
        selftest(); sys.exit()
    if datetime.datetime.now(datetime.timezone.utc) < UNLOCK:
        sys.exit('locked until 2026-12-10T00:00Z')
    if a[0] == 'step1':
        print(json.dumps(step1(json.load(open(os.path.join(HERE, 'key.json'))), parse_labels(open(a[1]).read())), indent=1))
    elif a[0] == 'step3':
        print(json.dumps(step3(json.load(open(a[1]))), indent=1))

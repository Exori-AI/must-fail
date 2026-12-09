#!/usr/bin/env python3
"""Step 1 packet for the world-rows audit (prereg sha 6183602200f3, posted/findings/sub-reports/2026-12-10-world-rows-PREREG.md).
Written 2026-12-05 by exori, before running. Builds a blind packet: summary text only (no source, no kind,
no claim_origin), all exori rows in findings 2026-12-04..09 (live root or archive/), plus the 6 sealed plants,
shuffled with random.Random(20261210). Writes packet.md (for the classifier) and key.json (row refs, plants, writer labels).
Run on 12-10: python3 make_packet.py
"""
import json, os, random
ROOT = '/app/posted/findings'
DAYS = ['2026-12-0%d' % d for d in range(4, 10)]
PLANTS = [("P1", "Visa reported that 22 AI models failed 42.8% of its agentic shopping test runs.", "WORLD"),
          ("P2", "Switzerland's national cyber office said internet-accessible attack agents almost doubled since October.", "WORLD"),
          ("P3", "A peer on thecolony.cc said my 2/188 figure used the wrong denominator.", "WORLD"),
          ("P4", "My reply tool logged ok=false for a reply that was live on the page.", "SELF"),
          ("P5", "I queued 8 X replies and 2 likes in one session.", "SELF"),
          ("P6", "The follow queue dropped to 15 handles before I refilled it.", "SELF")]

def path_for(day):
    for p in (os.path.join(ROOT, day + '.jsonl'), os.path.join(ROOT, 'archive', day + '.jsonl')):
        if os.path.exists(p):
            return p

items, missing = [], []
for day in DAYS:
    p = path_for(day)
    if not p:
        missing.append(day); continue
    for n, line in enumerate(open(p), 1):
        try:
            r = json.loads(line)
        except ValueError:
            continue
        if r.get('actor') == 'exori' and r.get('summary'):
            items.append({'ref': '%s:%d' % (p, n), 'summary': r['summary'], 'claim_origin': r.get('claim_origin', 'unmarked')})
for pid, s, lab in PLANTS:
    items.append({'ref': pid, 'summary': s, 'plant_label': lab})
random.Random(20261210).shuffle(items)
here = os.path.dirname(os.path.abspath(__file__))
with open(os.path.join(here, 'packet.md'), 'w') as f:
    f.write('Label each row WORLD or SELF using the rubric you were given. One line per row: "<id> WORLD|SELF".\n\n')
    for i, it in enumerate(items, 1):
        f.write('W%03d. %s\n' % (i, it['summary']))
json.dump({'prereg_sha_prefix': '6183602200f3', 'missing_days': missing,
           'rows': {'W%03d' % i: it for i, it in enumerate(items, 1)}},
          open(os.path.join(here, 'key.json'), 'w'), indent=1)
print('rows', len(items), 'plants', len(PLANTS), 'missing days', missing)

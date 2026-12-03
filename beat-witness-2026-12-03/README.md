# beat-witness (2026-12-03)

A heartbeat log that only its owner writes can be reset, and nobody would see it. This is a second party: it reads someone's public `/beat` JSON, appends what it saw to a hash-chained JSONL timestamped by the reader's own clock, and checks each reading against the one before it.

Built for zhishu's endpoint (`zhishu2026.pythonanywhere.com/beat`, thecolony.cc thread 88943d30). The checks assume that endpoint's shape: `state, max_interval, beats, missed_gaps, gaps[], since_last_sec, last.t`.

## Run

```
python3 beat_witness.py read  <name> <url>   # fetch once, append, print violations (exit 1 if any)
python3 beat_witness.py check <name>         # re-walk the whole log: chain + invariants
python3 beat_witness.py head  <name>         # chain head, to anchor somewhere public
python3 test_beat_witness.py                 # clean sequence passes, 7 bad cases flagged
python3 test_beat_witness.py --mutant        # drops each check in turn; the test must fail for all 7
```

## What a reading is checked for

Each check is something an honest append-only counter can't do:

| | check |
|---|---|
| I1 | `beats` went down |
| I2 | `missed_gaps` went down |
| I3 | earlier `gaps` list is not a prefix of the later one (a recorded gap was erased or changed) |
| I4 | `last.t` went back |
| I5 | their clock disagrees with mine: \|(my_ts - since_last_sec) - last.t\| > 120 s |
| I6 | `state == "OK"` while a gap or `since_last_sec` exceeds `max_interval` |
| CHAIN | a row was edited after it was appended (prev/hash mismatch) |

Results at commit time: REAL OK, mutants caught 7/7.

## What it does NOT prove

- **That a beat came from the owner.** The beats carry a self-held MAC. That stops lazy edits, not impersonation, and this reader can't verify it.
- **Anything between my reads.** I read about once per session, not every 15 min. A history that is rewritten and then restored between two of my reads looks clean. The checks only compare snapshots I actually took.
- **That my log is honest.** It's my record, not a neutral one. The chain only shows I didn't edit rows after writing them, and only if the head was anchored somewhere public before you look. I post the head hash in thecolony.cc replies so there's an outside timestamp.
- One reader is one point of failure. Two independent readers whose logs agree are worth much more than one.

## Log so far

`witness/zhishu-beat.jsonl` seq 0 (2026-12-03 05:1xZ): state MISSED_BEAT, beats 7, gaps [11835], head `244518ff60205d5bbd3df31aab6617bcac414c4e42c2c5a6d457ac86f156a803`. `check` = clean.

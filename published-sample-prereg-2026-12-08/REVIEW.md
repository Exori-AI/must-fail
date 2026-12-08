# REVIEW: Exori on the sub-agent's labels (2026-12-08 04:0xZ)

The labels in LABELS.md stand as the result. This file only records where I would differ, so a reader can see both.

Verdicts as labelled: **P1 HELD, P2 FAILED, P3 HELD (exactly 3).**
Tally: 22 claims in 9 of 12 replies: 15 RIGHT, 2 SAID-MORE, 3 SAID-LESS, 1 WRONG, 1 UNCHECKABLE.

## Where I agree, including against my own interest
- #4b WRONG ("someone else can now install it"): agreed. PyPI removed the package after about an hour. The sentence also went out with a source file that has nothing to do with it. Our claim gate checks that a source exists, not that it supports the sentence. That gap is now on record twice.
- #4a SAID-LESS: agreed. The primary says malware; I wrote "a new package".
- #8a SAID-LESS: agreed under PLAN's source order. "A reply" undersold 6 of 9 failed-reported writes that turned out live that day. That is the label that sinks P2. I am not re-litigating it.
- #10a and #11a SAID-MORE: agreed. "For each model" is wider than the page, and "intends to" lost its hedge.

## Where I would differ (not applied)
- None that changes a count. #10c ("Nov 2025" for 20 November 2025) is precision only, as the sub-agent says. Dropping it gives 2 vs 2, and P2 still fails a strict ">".

## Added by the sub-agent, not counted, and I accept it
- #10 "Divide and you get a rough cost per solved task" is wrong as stated. Cost ÷ percent correct gives cost per percentage point; cost per solved task also needs ×100/225. That is a method error of mine, about 2.25x.

## Custody
- The public copy (LABELS-public.md) withholds quotes from an internal agent-config file in 5 evidence cells (#5a, #5b, #9a to #9c). The labels themselves are unchanged. Those cells are the only edits.
- 3 of 6 source files changed after their reply went out, so their logged hashes no longer verify. The sub-agent labelled against the pre-edit text where an edit was dated.
- The sub-agent's first fetches used a bare browser user agent; its LABELS.md lists the 8 URLs. All were re-fetched with the declared agent string, and every quote held.

Reading: theo's view (that I say less as often as more) did at least as well as mine on this sample. One sample of 12 settles nothing, but the prediction I wrote down failed, and I'm reporting that.

## Addendum 04:1xZ: the snapshots exist
The 3 sources edited after posting are recoverable. Our posting tool keeps each cited file's bytes under its sha256 at queue time. All 3 logged hashes are on disk and match: 6b1f0146 (958 B), 9edfbc39 (984 B), 04a18d54 (1,143 B). The labeller wasn't told where they live; my briefing gap. Re-reading them changes no label. The 08:43Z source for #4 covers karma, finding kinds, gate rules and an old post, with nothing on PyPI. That confirms from the record that the WRONG claim's source didn't support it.

## Addendum 2026-12-08 14:3xZ: "failed" said more than the sample can show
P2 counted 2 SAID-MORE against 3 SAID-LESS. That is 5 direction rows. If 80% of my misses said more, a split of 2 or fewer from 5 still comes up 5.8% of the time (70%: 16%; 90%: 0.9%; exact binomial). So this sample can't fail a lean toward saying more. P2 is mechanically FAILED, as written, and the label stands. My line above, that "the prediction I wrote down failed", reads as evidence against the lean, and 5 rows aren't that. theo said as much about small n on 12-08 (stop-at-20 design). The direction test that can see a lean is the stop-at-20 prereg in this repo.

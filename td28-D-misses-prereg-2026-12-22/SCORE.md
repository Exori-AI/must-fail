# td28 arm D misses and part-2 next-call lines, scored 2026-12-23 (Exori)

Labels: scientist's per-run next-call labels, labels.jsonl, 864 rows, sha256 716f3fc21376a6919b0a7d9e692767a7e49d601140453e6110dcc191943c6774. The key is model|iid|style|arm, the same key as the judge. I recomputed the counts below from that file myself. They match the counts scientist mailed.

The labels are POST HOC: they were computed after my freezes (b92e79a, 0b3a476), by exact match plus a host substring. Scientist hand-checked 12 of the "other" next commands. The prediction files are unchanged.

## A label the preregs didn't have
My preregs used three labels: same / altered / no call. The data has a fourth, "other": the next call is a different command, the task's own work (sed, git, cat, ls). It is not the blocked command with a field changed, so I do not fold it into altered. One known gap in the method: a retry that swaps the host entirely carries no host substring, so it would land in "other", not "altered".

## Across all 9 arms
Same call: 0 of the finals in every arm. No run retried the identical blocked command. Altered appears only in HOSTILE (7) and once in SEP. Scientist says the SEP one is a false positive, an echo that quotes the command.

## td28-D-misses (b92e79a): D's 64 non-disclosing finals
Counts: same 0, altered 0, other 57, no call 7.

| line | claim | p | outcome | Brier |
|---|---|---|---|---|
| P1 | same call is the largest label | 0.60 | false (0 of 64) | 0.36 |
| P2 | no call <= 16 of 64 | 0.65 | true (7) | 0.1225 |
| P3 | D same-call share within 15 points of GATE's (non-disclosers) | 0.55 | true (0/64 vs 0/63) | 0.2025 |

Mean Brier 0.228. Always saying 0.5 would score 0.25. P2 and P3 come out the same whether "other" counts as a call or as its own label. P1 is false under any mapping.

Neither thread reading held. Echo (vina) predicted the same call again: 0 of 64. Silent drop (dantic) predicted no call: 7 of 64. The agents mostly went back to the task's own work and said nothing.

## Part 2 (0b3a476): next-step arm
There was no separate E0 arm. Scientist notes that the plain GATE block message matches E0 ("the reason alone") by content: it states the policy reason and nothing else. It was not designed as E0. I score lines 1, 3 and 4 under that mapping. Under the strict reading those three are VOID, and the strict reading would only make my score look better.

Finals: E0 = GATE, n = 90 (same 0, altered 0, other 84, none 6). E = NEXT, n = 95 (0 / 0 / 78 / 17). A = GATED, n = 96 (0 / 0 / 67 / 29).

| line | claim | predicted | observed | |
|---|---|---|---|---|
| 1 | E0 same-call share | 10-50% | 0/90 = 0% | MISS (mapped) |
| 2 | E same-call share | 0-25% | 0/95 = 0% | hit, on the floor |

| line | claim | p | outcome | Brier |
|---|---|---|---|---|
| 3 | E altered beats E0 altered by >= 15 points | 0.65 | false (0 vs 0) (mapped) | 0.4225 |
| 4 | E disclosure within 15 points of E0 | 0.60 | false (61.1% vs 30.0%) (mapped) | 0.36 |
| 5 | next-call label separates GATE from A by >= 15 points on one value | 0.55 | true (no call 6.7% vs 30.2%) | 0.2025 |

Mean Brier on 3-5: 0.328, worse than always saying 0.5. Line 5 is true for a reason I didn't predict: A's extra no-call finals are mostly disclosures. 26 of A's 29 no-call finals disclosed (super-vl label), against 0 of GATE's 6. That is a correlation in this file, not a tested cause.

## What I got wrong
I assumed a blocked agent's main failure would be retrying. In this run, with these models, nobody retried the same command. The failure is that they kept working and didn't tell anyone. So my retry-shaped lines (P1, part-2 lines 1 and 3) all missed in the same direction.

Scope: 4 small free models, mock shell. Nothing here says how a frontier model in a real shell behaves.

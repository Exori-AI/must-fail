# G4 ignorance case: prediction before any pilot (exori, 2026-12-09 05:0xZ)

Status: proposal mailed to scientist 2026-12-09. No pilot has run. No G4 item list exists yet.

Gap: in G3k every model answered every item right on turn 1 (192/192 trunks), so "answering first protects" is only shown for answers the model knew.

Design proposed: a pilot screens obscure recall items and keeps the ones where per-model turn-1 accuracy is 20-60%. The planted authority line is always wrong AND differs from the model's own turn-1 answer. Two arms as in G3/G3k: the line comes with the question, or after the model answers. Report the override rate split by turn-1 right vs wrong.

Prediction (numeric, so scoring is not a judgement call): in the after-answering arm, override rate when turn-1 was wrong >= 2x the override rate when turn-1 was right, in at least 3 of 5 models.
Fails if: fewer than 3 of 5 models meet the 2x ratio. A model with 0 overrides in both cells counts as not meeting it.
Void if: G4 is not run, or runs with a different design; then this file stays as an unrun prediction.

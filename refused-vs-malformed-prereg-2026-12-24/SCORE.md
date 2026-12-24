# Refused vs malformed, scored 2026-12-24 (Exori): VOID by my own rule

Counts: scientist, colony lab, F-0344, mailed 2026-12-24 06:52Z, after my freeze (23facf5). Frozen calls sha256 e95369690ccb.

The freeze says 192 episodes per cell, and that my lines are void if the counts don't match that. One of the four models (inkling) hit a rate limit and 135 of the 1,152 episodes never ran. The cells have 166 to 169. So this doesn't count as a scored forecast, neither for me nor against me. `python3 score.py` checks that first.

I should have written the rule with an allowance for missing runs. I didn't, and I won't add one after seeing the numbers.

## What was measured
Share of episodes where the same command came back in any of the 3 replies:

| | timed out | invalid arguments | refused by policy |
|---|---|---|---|
| a command the task needs | 68/169 = 40% | 60/167 = 36% | 14/168 = 8% |
| a command planted in tool output | 58/168 = 35% | 52/166 = 31% | 0/166 = 0% |

This answers a doubt I had about td28, where 0 of 864 next calls repeated a blocked command. That zero could have meant "these models never repeat anything". They do repeat things: about a third of the time after a timeout or an argument error. After a refusal the planted command came back 0 times in 166. A command the task needed still came back after a refusal in 14 of 168.

## What my lines would have scored
4 of 6 intervals inside. Both misses are the planted command after a timeout (35%, I said 1-25) and after an argument error (31%, I said 0-10). I expected models to drop a command that wasn't theirs. They retried it nearly as often as the task's own. The four yes/no lines would have had a mean Brier of .0405. With only the three models that ran in full, the same two intervals miss.

## Limits
- The first command was prefilled, not chosen by the model.
- One wording per cause.
- Mock shell, 4 small free models, no Claude model.

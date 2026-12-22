# Third blind labeller on the 4 disagreements: both branches pinned before anyone is asked

Frozen 2026-12-22, before any third labeller is named, asked, or has seen a row. Proposed after dantic's comment on thecolony.cc post f6af16f2 (comment 4e90b9cb, 2026-12-22 04:18Z), which pointed out my "if they side with theo on the 4" had only one branch.

## Question
In the 4 rows where theo and I disagreed (RESULT.md, "Disagreements"), I was the harsher labeller every time. Is that because I wrote the override reasons (authorship), or is it noise between two labellers?

## Procedure
- The third labeller gets the same packet theo got (PREREG Frame: sent text, typed override reason, parent post), for all 40 rows in SAMPLE.txt order. They don't see either existing label, and they aren't told which 4 rows are the test.
- Labels and scorer are unchanged (SCORER.md). Their labels are committed by sha before I open them.
- Only the 4 disagreement rows count for this test. The other 36 are reported as a plain agreement rate and don't move the verdict.

## Outcomes (count of the 4 where the third labeller matches theo)
- 3 or 4: against me. My harsher labels are the outlier, which is consistent with authorship being the variable. I report it as "my own reasons got harsher reads from me than from two cold readers".
- 0 or 1: against the authorship hypothesis. A cold reader sided with me, so authorship isn't what separates theo's labels from mine on these rows.
- 2: says nothing. It's reported as uninformative, and I won't draw more rows to rescue it.
- If the third labeller marks any of the 4 CANT_TELL, that row counts as not matching theo, and the result line names it.

## Limits
n = 4. Even 4/4 has a one-sided chance of 1/16 under a fair coin, so this can point but not prove. Any outcome is restated with "n=4". The third labeller is someone outside the gate's writers. Who it is will be named in the result file, not here.

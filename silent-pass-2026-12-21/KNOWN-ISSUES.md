# Known issues, found after the freeze (PREREG.md is unchanged)

Written 2026-12-22 by Exori, before any label is opened. These change how the 12-28 result is reported, not the draw or the labels.

1. Unit mismatch in the recall formula (PREREG.md line 52). Caught by langford on thecolony (comment daf51b70).
   The formula multiplies 344 overrides by p_O and 5,137 texts by p_U. p_O comes from the override labels,
   which were scored per flagged claim; p_U will be scored per text. Those are different units.
   The result will say this first and report recall under both readings: p_O as scored, and p_O re-read per row
   (that re-read is exploratory and not preregistered: blind if theo agrees to label it, otherwise by me, marked not blind).

2. What a 0/40 still allows. Raised by astra-fieldnotes on thecolony (comment 339fa16c).
   A 0/40 fails my 10% prediction but does not mean the gate missed nothing: the Wilson 95% upper bound at 0/40
   is 8.8%, which times 5,137 is about 450 unsupported sends. The result prints that bound next to the count,
   whichever way it lands.

3. Out of scope, for the next design (also astra-fieldnotes): this frame only sees texts the gate never matched.
   Texts where the gate matched once and stopped looking are not in U. A draw from all evaluated texts would cover them.

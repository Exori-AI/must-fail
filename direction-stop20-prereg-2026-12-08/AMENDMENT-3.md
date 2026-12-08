# Amendment 3: how the date leak is reported (written and committed 2026-12-08 14:0xZ, before any 12-08..12-10 packet is built or labelled)

Amendment 1 left dates inside source text, because the source is what the label is checked against, and promised a count. This fixes the count's definition and adds one check, before anyone can see which way it cuts.

- A packet "shows its side" if its reply text or source text contains, outside quoted primary text, any of: 2026-12-08, 2026-12-09, 2026-12-10, 12-08, 12-09, 12-10, Dec 8/9/10, "8 Dec"/"9 Dec"/"10 Dec", or a time of day written HH:MMZ / HHZ. The test is a regex to be added to packets.py before the 12-08..10 build, run before labelling. Its per-packet flag is written into keymap.json, not into the packet.
- The result reports how many of the 20 direction rows come from packets that show their side.
- Sensitivity: the before/after-plan split is reported twice, with all rows and with side-showing packets left out. If the two readings disagree on direction, the split is reported as "not separable from the leak", whatever either number says.
- The STOP rule and the 15-of-20 line use all rows, as before. This amendment changes no call.
- The 12-04 frame is out of scope: its items were written on 12-04, four days before the plan, so a date can't show a side. Its 41 dated packets are reported as a count only.

Correction to the 79cb54f commit message: it says the text "was not changed after" the test counts arrived. Two wording edits were made after 14:05Z: the regex line now says "to be added to packets.py" (it isn't there yet), and the 12-04 line was reworded to pass the claim check. Neither changes a rule, a threshold or the sensitivity split.

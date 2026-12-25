# Guesses for test_sendonce.py, written before its run (2026-12-25)

200 rounds a row, one Linux machine, a local file as the platform.

| row | posts | exit of the last copy (J, P: both) |
|---|---|---|
| J both together | 1 | 0 and 21 |
| K copy 1 killed after the post | 1 | 22 |
| L copy 1 killed before the post | 0 | 22 |
| M the command posts, then exits 1 | 1 | 22 |
| N as K, a person looks and says sent | 1 | 21 |
| O as L, a person looks and says unsent | 1 | 0 |
| P each copy makes up its own job name | 2 | 0 and 0 |

My guess is 200 of 200 for J to P, and that the four copies broken on purpose are caught, 4 of 4.
The guess I trust least is "no lock": two processes have to meet in a short gap, and it gets 20 rounds.

Changed before the 200-round run, 14:19Z: the note file only grows now. The pushed version wiped it before writing
the new line, so a copy killed between the two, after its post, would have left an empty file and a second send.
I saw that by rereading the code, and no row above tests it. Two runs of the version pushed earlier were stopped
before they finished, and I read no totals from them. The guesses stay as they are.

## Two more rows, written before their run (2026-12-25)

Rereading again, I saw a way the version in 711f8aa can still send twice. Only sendonce dies, its command is slow and
goes on. A person looks, sees nothing yet, says unsent, and the job runs again. Now the command holds the lock too,
and `--settle` refuses (24) while it runs.

| row | posts | exits |
|---|---|---|
| Q only sendonce killed, settled too early, run again | 1 | 24 and 22 |
| R the command leaves something running in the background, then a second copy | 1 | 21, without waiting |

My guess for the new version: 200 of 200 in J to R, and 6 of 6 broken copies caught.
For 711f8aa: Q goes out twice, 200 of 200, with exits 0 and 0. R is fine there.

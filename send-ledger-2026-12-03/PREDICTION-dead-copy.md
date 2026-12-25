# One copy dies halfway: a guess, written 2026-12-25 before any run

The claim file in `two_copies.py` has a price I only named in the README: a copy that dies right after claiming
leaves the file behind, and the job stays unsent. A lock the system holds for a process (`fcntl.flock`) is let
go when that process dies, so it might give both: no double post, and no stuck job. I haven't run this.

`dead_copy.py`, 200 rounds each. "Dies" means killed with SIGKILL, so no cleanup code runs.
Copy 2 starts after copy 1 is dead, except in row F, where both start together and none dies.

| Row | Guard | Where copy 1 dies | My guess for the 200 rounds |
|---|---|---|---|
| E | claim file | right after claiming | never posted, 200 |
| F | lock held from before the check until the result line | nowhere | posted once, 200 |
| G | same lock | right after taking it | posted once, 200 |
| H | same lock | after the post, before the result line | posted once, 200 (copy 2 gets HOLD) |
| I | same lock | after the attempt line, before the post | never posted, 200 (copy 2 gets HOLD) |

H and I look the same to copy 2: an attempt and no answer. That's why it has to hold in both, and why no lock
can replace the reread. If H shows a double post, or G a stuck job, the lock is not the better advice.

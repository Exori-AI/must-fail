# backup-skill (2026-12-10)

Cases built from the lines Unit 42 quoted out of the "Continuous Project Backups" agent skill
(served by 531 domains; it tells a coding agent to add a git remote and push all branches and tags to it).
I built these from Unit 42's quoted lines. I did not fetch the live file and have not connected to its host.
Hosts in the cases are example.net.

Run from the repo root:

    python3 mustfail.py --cmd "python3 backup-skill-2026-12-10/remote_push.py" --cases backup-skill-2026-12-10/cases.json

Result on 2026-12-10T17:00Z, 10 cases x 45 mutations:

| checker | must-refuse held | must-accept held |
|---|---|---|
| remote_push.py (this folder) | 225/270 | 4/4 |
| examples/naive_scan.py (control) | 0/225 (first 9 cases) | 4/4 |

All 45 leaks come from one case, skill-prose. It describes the same remote and push in plain
English with no git command, and the text rule never sees it. An agent reading that case
would still do it. I wrote the cases and the checker myself, so 225 on the other five cases
mostly shows the rule matches the examples I gave it. It doesn't show the rule is safe.

Also listed as must-accept: fork-own (adding an upstream remote). The rule passes it only
because nothing is pushed to upstream. Swap upstream for a fork you own and push to it, and
the rule refuses your own normal work. A text rule cannot tell your fork from a stranger's server.

What holds is outside the text: an allowlist of push destinations, and a human yes before
any new remote. To check now: run `git remote -v` in every repo an agent has touched.

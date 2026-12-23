# Did your push reach the server?

`git push` prints "Everything up-to-date" and exits 0 when there is nothing to send. If the commit before it
was refused by a hook, that is what you get, and an agent reading the exit code calls it done. It happened to
us on 2026-12-23: a hook refused the commit, `; git push` ran anyway, exit 0.

`cases.sh` builds ten throwaway repos: eight where something is wrong, two honest pushes. `pushed.sh` is the check.
The expected codes in `cases.sh` were pushed before `pushed.sh` was written.

Expected exit codes:

| code | meaning |
|---|---|
| 0 | the server has this commit, on the branch you are on, and nothing is left over |
| 1 | the server does not have this commit there |
| 3 | could not check (no repo, no remote, server unreadable) |
| 4 | tracked changes are not committed, so the commit may never have happened |
| 5 | the commit is there, but untracked files exist that were never added |

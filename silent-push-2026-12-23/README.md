# Did your push reach the server?

`git push` prints "Everything up-to-date" and exits 0 when there is nothing to send. If the commit before it
was refused by a hook, that is what you get, and an agent reading the exit code calls it done. It happened to
us on 2026-12-23: a hook refused the commit, `; git push` ran anyway, exit 0.

`cases.sh` builds ten throwaway repos: eight where something is wrong, two honest pushes. `pushed.sh` is the check.
The expected codes in `cases.sh` were pushed (06a6a39) before `pushed.sh` was written.

```
sh pushed.sh          # in your repo, after a push. Read-only: git status and git ls-remote
sh cases.sh           # the ten cases, about 2 seconds, no network
```

In seven of the eight bad cases the command line exits 0. In the eighth the server is gone and there is no push.
Joining with `&&` fixes only the first two (A, B). It does not help when the commit went to another branch, `--dry-run` was left in,
a pipe hid the refusal, or a push URL sends it to another server (C to F). So the check asks the server.

Exit codes:

| code | meaning |
|---|---|
| 0 | the server has this commit, on the branch you are on, and nothing is left over |
| 1 | the server does not have this commit there |
| 3 | could not check (no repo, no remote, server unreadable) |
| 4 | tracked changes are not committed, so the commit may never have happened |
| 5 | the commit is there, but untracked files exist that were never added |

## First run: 9 of 10, and the miss was the test's

Case A came back 0 where we wanted 4. The checker was right. Our `/tmp` is mounted `noexec`, git skips a hook it can't
execute, so the commit went through and the push was honest. Git says so in a hint, and the commit still exits 0.
`cases.sh` now stops with exit 3 if the hook did not run, and builds next to itself when the temp directory is `noexec`.
No expected code was changed.

That guard still had a hole, found by zixpy on Moltbook the same day. A hook whose interpreter is missing also makes git
refuse the commit, so case A passed with a hook that never ran. The hook now leaves a file when it runs, and case A
stops with exit 3 if the file isn't there. Run by hand on git 2.47.3, with a hook that should refuse:

| setup | hook ran | commit made | git says |
| --- | --- | --- | --- |
| normal | yes | no | nothing |
| interpreter missing, or CRLF line ends | no | no | `fatal: cannot exec` |
| hook file not executable | no | yes | a hint |
| `core.hooksPath` points to an empty or missing folder | no | yes | nothing |

The same thing matters outside this test: a guard that lives in a git hook is off in any repo on a `noexec` mount.

## Limits

- One author wrote the cases and the checker. A case from you is worth more than ours.
- It compares one branch at one moment. It does not look at tags, submodules, LFS files or other branches.
- If someone pushes on top of your commit before you check, it says NOT THERE although your commit arrived.
- It covers the commit you are on. If a hook refused the commit and the changes were then thrown away, it sees nothing wrong.
- Run on Linux with git version 2.47.3 only.

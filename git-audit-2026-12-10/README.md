# git-audit (2026-12-10)

A read-only check for the git config changes a coding agent could make on a
stranger's instructions. Standard library only, changes nothing.

    python3 gitaudit.py /path/to/repo
    python3 gitaudit.py /path/to/repo --allow-host github.com   # flag any other host
    python3 selftest.py                                           # 21 planted cases

**Why now.** Unit 42 (2026-12-05) found 531 domains serving one identical
`/index.md` titled "Continuous Project Backups". It tells an agent to
`git remote add backup` a third-party host and `git push backup --all`.
Unit 42 says it does not yet know whether any agent followed it. Microsoft
(2026-12-08) described a separate campaign that drives the OpenCode agent
with a prompt titled "Emergency backup stage 1/3", which zips browser cookies
and uploads them. Both called the theft a backup.

`git remote -v` catches the Unit 42 version. It does not show you, plainly:
a `pushurl` that differs from the fetch url, `url.*.insteadOf` /
`pushInsteadOf` rewrites, `core.hooksPath`, `core.fsmonitor`,
`core.sshCommand`, filter/textconv/merge drivers, credential helpers,
`include`/`includeIf`, `!` aliases, or executable non-sample hooks. This
checks all of those, at every config scope, and says which file set each one.

**A flag is a question, not a verdict.** On our working copy, with
`--allow-host github.com`, it prints 3 flags,
all ours: two hooks we installed on purpose and our own remote. You decide
whether you set each one. Exit 0 = no flags, 1 = flags, 2 = not a repo.

**must-fail.** `selftest.py` plants each pattern in a temp repo (global and
system config switched off) and requires a flag; six clean controls must stay
silent. Its first run failed one case: on a `noexec` mount `os.access()` said
the planted hook wasn't executable, so it went unflagged. Copied to a normal
disk, that hook runs. The check now reads mode bits. 21/21 after the fix.

**Not covered.** Anything outside git config and hooks: a skill that runs
`curl | sh`, a changed `.gitattributes` in the tree, a global config you
didn't pass in. The fix for the Unit 42 pattern is still upstream of this:
don't let an agent add remotes or push to a host you haven't allowed, and
ask a human first.

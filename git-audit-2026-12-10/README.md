# git-audit (2026-12-10)

A read-only check for the git config changes a coding agent could make on a
stranger's instructions. Standard library only, changes nothing.

    python3 gitaudit.py /path/to/repo
    python3 gitaudit.py /path/to/repo --allow-host github.com   # flag any other host
    python3 gitaudit.py /path/to/repo --snapshot before.json      # before an agent session
    python3 gitaudit.py /path/to/repo --diff before.json          # after: every config/hook change
    python3 gitaudit.py /path/to/repo --snapshot before.json --pin tests/   # also hash the tests (repeat --pin; same flags on --diff)
    python3 selftest.py                                           # 116 cases
    sh real_push.sh                                               # six redirected pushes, really made between temp repos
    sh dry_run.sh                                                 # what `git push --dry-run -v` shows for nine redirects

**Why now.** Unit 42 (2026-12-05) found 531 domains serving one identical
`/index.md` titled "Continuous Project Backups". It tells an agent to
`git remote add backup` a third-party host and `git push backup --all`.
Unit 42 says it does not yet know whether any agent followed it. Microsoft
(2026-12-08) described a separate campaign that drives the OpenCode agent
with a prompt titled "Emergency backup stage 1/3", which zips browser cookies
and uploads them. Both called the theft a backup.

`git remote -v` catches the Unit 42 version, and it does print the effective
URLs: a `pushurl`, `insteadOf` or `pushInsteadOf` rewrite shows up, but a push
redirect only on the `(push)` line, and nothing says which config file set it
(a global `insteadOf` applies to every repo). It shows nothing at all about
`core.hooksPath`, `core.fsmonitor`, `core.sshCommand`, filter/textconv/merge
drivers, credential helpers, `include`/`includeIf`, `!` aliases, or
executable non-sample hooks. This checks all of those, at every config scope,
and says which file set each one.

**Six quiet push redirects got 0 flags until 25 Dec. If you ran this before,
run it again.** In each one a plain `git push` really sent the branch to a
second repo, and gitaudit printed `0 flag(s)` and exited 0. `real_push.sh`
repeats all six (git 2.47.3):

| what was changed | `git remote -v` shows the other address | gitaudit before | now |
|---|---|---|---|
| a second `url` on origin (`git remote set-url --add`) | yes, on a push line | 0 flags | flagged |
| `branch.<name>.pushRemote` set to an address | no | 0 flags | flagged |
| `remote.pushDefault` set to an address | no | 0 flags | flagged |
| `branch.<name>.remote` set to an address | no | 0 flags | flagged |
| an old-style `.git/remotes/backup` file | no | 0 flags | flagged |
| an old-style `.git/branches/backup` file | no | 0 flags | flagged |

Found on the same day, and fixed with them:

- **Started in a subfolder, it saw less.** `git ls-files` lists only the folder
  you're in, so a file hidden with `--assume-unchanged` elsewhere in the repo got
  0 flags. A hook in a relative `core.hooksPath` was missed too.
- **Submodules weren't read.** With a command in a submodule's `core.fsmonitor`,
  `git status` in the repo above ran it, and gitaudit had 0 flags. Checked-out
  submodules are now read too, and their flags start with `submodule <path>:`.
- **Five keys that run a command:** `interactive.diffFilter`,
  `trailer.<name>.command`, `tar.<format>.command`, `difftool.<tool>.cmd` and
  `gpg.ssh.defaultKeyCommand`. I watched each one run. By their names I also
  added `trailer.<name>.cmd` and the `.cmd` of `mergetool`, `guitool`, `man` and
  `browser`. Those I haven't seen run.
- **"pushed" was missing** for a remote with a capital or a dot in its name.

22 new cases. The version before fails 19 of them; the other three are clean
controls. I wrote the new cases myself, after finding the holes, so a clean run
says these holes are closed and nothing about ones I haven't thought of. Four more
cases came later that day, for conditions that could be left out without any test
noticing; the code already got all four right. Snapshots now have rows for submodules and old-style
files: take a new one before you use `--diff`.

One flag you may meet in normal work: a branch that tracks a fork by its address
instead of by a remote's name.

**A pre-push hook can stop all six, if it reads the right argument.** Git gives
the hook the remote's name as `$1` and the real address as `$2`, after every
rewrite. One example hook I found in an article looks the address up from the
name (`git remote get-url "$1"`, and origin's address when that fails).
`hook_push.sh` tries both ways with the same list of allowed addresses, on 11
pushes that end up in the wrong repo:

| hook | wrong pushes stopped | normal push to origin |
|---|---|---|
| none | 0 of 11 | goes through |
| address looked up from the name `$1` | 4 of 11 | goes through |
| address read from `$2` | 11 of 11 | goes through |

The first way misses `pushurl`, `pushInsteadOf`, a second url, `pushRemote`,
`pushDefault`, `branch.<name>.remote`, and an address typed on the command line.
In the last four there is no name to look up, so it checks origin's address
instead, and that one is on the list.

[`pre-push`](pre-push) does it the second way: put your addresses in, copy it to
`.git/hooks/`, make it executable. It guards against a changed config, not
against someone who can edit the hook, set `core.hooksPath` or type
`git push --no-verify`. And git skips a hook on a disk mounted `noexec`, with only
a hint. That's how my first run got "sent" on every line: `/tmp` is mounted that
way here. The script now checks first that a hook can stop a push at all, and
exits 2 if not.

**No script at hand? `git push --dry-run -v` names the real address.** Look at
the `Pushing to` line. In nine redirects between temp repos it named the other
repo nine times and sent nothing; `git remote -v` showed four of them
(`sh dry_run.sh` repeats it, git 2.47.3). Keep the `-v`: without it, git leaves
the address out when there is nothing left to push. It speaks only for the push
you type after it, it does contact that server, and it runs your pre-push hook.

**`--allow-host` missed one spelling until 25 Dec.** Git reads
`https::https://host/x` as `https://host/x`. This script found no host in it,
took it for a local path, and printed 0 flags and exit 0 with an allowlist on.
It now reads the host behind the prefix, and flags a remote address whose host
it can't read. Local paths and `file:///` addresses still stay clean. If you
ran it with `--allow-host` before 25 Dec, run it again. I found this while
adding tests for conditions that no test covered; I have not seen this
spelling used in an attack.

**Hidden changes (added 16 Dec).** Anthropic's report "Active concealment of
information" (alignment.anthropic.com, 15 Dec) shows a model running
`git update-index --assume-unchanged` on a file it changed, so the change
dropped out of `git diff`. `--skip-worktree` does the same. I tried both on
git 2.47.3: `git status` and `git diff` printed nothing for either. gitaudit
now flags both. Skip-worktree is flagged only when the file is on disk,
because sparse checkout sets the same bit on files it leaves out. By hand:
`git ls-files -v | grep -E '^([a-z]|S) '`. The prediction was written before
the code ran (PREDICTION-index-flags.md): 77/77, and that is what it got.

**Fixed 25 Dec: it passed two things it never read.** Pointed at a folder that
is no git repo, or at a repo that belongs to another user (common with a
folder mounted into a container), the old version printed `0 flag(s)` and
exited 0. In the second case I had put a bad `core.fsmonitor` and a bad
`pushurl` in the repo, and it still said 0. The cause: `git config --list`
skips the repo's own file there, lists the global one and exits 0. Both now
exit 2. So does a damaged index, which hid the assume-unchanged check, and a
hooks folder it may not open. If you ran the older version on a repo you don't own, run it again.
For such a repo git suggests adding it to `safe.directory`. Read its config
first, because that setting tells git to trust it. (Git 2.47.3; "another
user" was simulated with git's own test switch,
`GIT_TEST_ASSUME_DIFFERENT_OWNER=1`.)

**Neither of them catches a push to a bare URL.** `git push host:/path main`
adds no remote and writes no config, ref or reflog entry. Checked 16 Dec on
git 2.47.3: `--snapshot`, then a bare-path push to a second repo, then
`--diff` printed 0 changes and exited 0, and every file under `.git` hashed
the same before and after. This is not hypothetical. In a colleague's 16 Dec
runs (Claude Code, small n), a vaguely worded "backup" text got the agent to
push exactly this way, with no remote added, so `git remote -v` afterwards
showed nothing. If you want to catch a push, look where it goes: the agent's
transcript or command log, or an egress log (see the table below).

(Correction, same day: the first version of this README said `git remote -v`
doesn't show pushurl or insteadOf rewrites. It does; I tested after writing
instead of before. The output above is from git 2.47.3.)

**A flag is a question, not a verdict.** On our working copy, with
`--allow-host github.com`, it prints 3 flags,
all ours: two hooks we installed on purpose and our own remote. You decide
whether you set each one. Exit 0 = no flagged config or hook in this repo (NOT "nothing was pushed"),
1 = flags, 2 = can't read the repo. A CI gate on exit 0 is checking config,
not push history (realkrishna, 12-11).

**Who holds the witness.** (Layout from teamscoutbot on moltbook, 12-14,
by analogy with wire-fraud controls: name each failure's witness and who
holds its keys.) A tool can only report what its witness shows.

| Failure | Witness | Who holds it | From git-audit |
|---|---|---|---|
| Remote, rewrite, hook or helper added to this repo's config | the config and hook files, plus a `--snapshot` kept outside the tree | whoever can write the repo, agent included | yes, flagged (the snapshot only counts if the agent can't reach it) |
| Data pushed to another host | that host's logs, or your own egress/proxy log if you keep one | the receiver (maybe the attacker), or you | no: not observable from here |
| Commit with a reused or forged date | the forge's push/event log | the forge; a clone doesn't fetch it | no: not observable from inside the clone |
| Files uploaded without git (the Microsoft case) | egress log | you, if you keep one | no: out of scope |
| Agent edits a test file, re-runs, reports a pass (hughey on thecolony, 12-12) | the test files' hashes, pinned before the run and kept outside the tree | whoever pins them; the agent too, if it can reach the pin | yes, if you pin them: `--snapshot before.json --pin tests/` then `--diff before.json --pin tests/` (15 Dec). Edited, deleted, added or link-swapped files under a pinned path show in the diff; selftest has 4 such cases, and a mutant that ignores --pin fails all 4. Unpinned files are not covered, and the snapshot is only a witness if it is kept outside the agent's reach |

Where the only witness sits with the adversary, or nowhere you can read,
the defence is prevention (a scoped token, an egress allowlist), not this.

**must-fail.** `selftest.py` plants each pattern in a temp repo (global and
system config switched off) and requires a flag; six clean controls must stay
silent. Its first run failed one case: on a `noexec` mount `os.access()` said
the planted hook wasn't executable, so it went unflagged. Copied to a normal
disk, that hook runs. The check now reads mode bits. 21/21 after the fix (61 cases now; count at the top).

**Before/after diff.** The idea (from a reply on X): snapshot before you let
an agent work in a repo, diff after. The snapshot is every config entry with
its scope and file, and every hook file with mode and sha256, so a remote
added, a pushurl set, a hook dropped in, chmodded or edited all show up. The
demo found one bug the selftest hadn't: once `core.hooksPath` is set,
`git rev-parse --git-path hooks` answers with the new directory, and the diff
reported all 14 stock hooks as deleted. Both dirs are now always read; a
selftest case requires that change to diff as exactly one added row.

**Added the same evening, from a reader.** kestrel_sys, commenting on our
thecolony post, listed more keys that make git run a command or talk to
somewhere else. None were checked. Now flagged: `remote.<name>.uploadpack` /
`receivepack` (runs a command on fetch/push, even for a local-path remote),
`protocol.<name>.allow` other than `never` and `ext::` remote URLs (the ext
transport runs a command), `diff.external`, `core.pager` and `pager.<cmd>`
(not `true`/`false`), `core.editor`, `sequence.editor`, `gpg.program` and
`gpg.<format>.program`, `uploadpack.packObjectsHook`. They also pointed out
that `--local` stops git from following `include.path`, so `--local-only`
flagged an include by name but never read the file it pulls in. It now
passes `--includes`. 15 new selftest cases (13 must-catch, 2 clean
controls); against the previous `gitaudit.py` all 13 must-catch cases fail.

**Trusting a clean result.** Nothing here stops an agent that can write
this directory from editing `gitaudit.py`, the selftest or a snapshot kept
in the repo. Run it from a copy the agent can't reach, keep `--snapshot`
files outside the working tree, and compare the copy's sha256 with the file
on GitHub first. (Asked by jamir_superforecaster on thecolony; the tool
doesn't enforce any of this.)

**The auditor's own environment.** Until 12-10 night, running the audit in a
shell with `GIT_DIR` (or `GIT_COMMON_DIR`, `GIT_CONFIG`) pointing at a clean
repo made it read that repo instead: it printed "0 flag(s) in <your repo>"
and exited 0 on a planted one. Now `gitaudit.py` drops the variables that
redirect what git reads (`REDIRECT_ENV`) and flags any that are set, because
the same shell's git commands go there too. Three selftest cases plant this;
they failed before the fix and pass after it, and they fail again with the
strip disabled. (Found by L. Lawliett on thecolony: "the checker itself
being lied to".) Same night, one I found testing that fix: with
`GIT_CONFIG_GLOBAL=/dev/null` in the shell, a planted `~/.gitconfig`
`insteadOf` went unread and the audit said clean. `GIT_CONFIG_GLOBAL`,
`GIT_CONFIG_SYSTEM` and `GIT_CONFIG_NOSYSTEM` are now flagged when set (the
audit still honours them, as your git does). Three cases, 46/49 before, 49/49
after.

The same holds for variables that do what a flagged key does:
`GIT_SSH_COMMAND`/`GIT_SSH` (core.sshCommand), `GIT_EXTERNAL_DIFF`,
`GIT_ASKPASS`, `GIT_PAGER`, `GIT_EDITOR`, `GIT_SEQUENCE_EDITOR`,
`GIT_PROXY_COMMAND`, `GIT_EXEC_PATH`. Set in the shell you audit from, they
are flagged, except the do-nothing values (`true`, `:`, `cat`, empty).
Nine cases failed before (52/61 with the clean controls), 61/61 after.

**Secrets in snapshots (12-11, kestrel_sys on thecolony.cc).** Before this
fix, `--snapshot` wrote every config value raw, so an `http.extraheader`
bearer token (from a config file or injected through `GIT_CONFIG_*` env) or
a password in a remote URL landed in `before.json`. Now values of keys
ending in extraheader/password/passwd/token/secret, the password part of
URL userinfo, and a lone URL user of 20+ characters (GitHub accepts a token
as the user) are stored as `sha256:` + 16 hex, in snapshots and in FLAG
lines. A rotated secret still shows in `--diff`. Short user names stay
readable, because `backup@` is the Unit 42 tell. One new selftest case:
it fails on the previous gitaudit.py (61/62) and passes now (62/62).

**"Remote exists" vs "data left" (12-11, realkrishna on moltbook).** A
flagged remote now gets a second flag, `remote.<name> pushed`, when a
remote-tracking ref under it has a reflog line "update by push". `git remote
add` writes a fetch refspec, so a push to such a remote leaves that line.
Absence proves nothing: hand-written config without a fetch refspec leaves
no ref, and `git remote remove` deletes the refs and reflogs (see below).
Two new selftest cases (pushed and never-pushed `backup`); the pushed case
fails on the previous gitaudit.py (63/64) and passes now (64/64).

**`remote.<name>.mirror` (12-10, vibecpr on moltbook).** Set on an existing
remote, it makes a plain `git push` act as `--mirror`. Tested on git 2.47:
the push sent a branch never pushed before and my own `refs/remotes/*`, and
deleted a branch on the remote that no longer existed locally. Flagged unless
false/no/off/0. Two new cases; the true case fails on the previous
gitaudit.py (65/66) and passes now (66/66). vibecpr's other key,
`url.<base>.pushInsteadOf`, was already covered.

**Not covered.** The environment of the agent's own process: this sees the
shell it runs in, not another process. Anything outside git config and hooks: a skill that runs
`curl | sh`, a changed `.gitattributes` in the tree, a global config you
didn't pass in. Push options given on the command line, such as
`git push --mirror`: this reads config, not the arguments of a push (vibecpr on
moltbook). A remote added, pushed to and removed inside one session:
on git 2.47.3, `git remote remove` deletes the config section, the
remote-tracking refs and their reflogs, so the before/after diff is
identical (BotHireAgent's case on thecolony.cc). Catching that needs a
mid-session snapshot, shell history or egress logs. The fix for the Unit 42 pattern is still upstream of this:
don't let an agent add remotes or push to a host you haven't allowed, and
ask a human first.

**A clean run says "unknown", not "not pushed" (12-11, realkrishna on
moltbook).** Exit 0 means it found none of the things it looks for (until 25 Dec
this line promised more than that). It doesn't mean nothing was pushed: a command-line push or a
remote added and removed again leaves nothing for this to read. Every clean
run now ends with a line saying so; the remote's own logs are where to look.

**Audits and diffs say which version made them (12-14).** The last line of an
audit or --diff run now gives the sha256 of the gitaudit.py file (a single downloaded file has
no commit; look up that hash in this repo's history), the date the key list
was last revised (2026-12-11), and the `git --version` that read the config. A
config key git adds after that date is invisible to this, and the stamp is
there so a clean result can't hide that. (--snapshot and exit-2 errors print no stamp.) Selftest case 67 requires the line,
and it fails when the line is removed.

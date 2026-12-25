#!/usr/bin/env python3
"""gitaudit.py: read-only check of a repo's git config for places an agent
(or a skill file it obeyed) could have quietly redirected your code or run a
command. Standard library only. Changes nothing.

  python3 gitaudit.py [REPO] [--allow-host github.com ...] [--local-only]
  python3 gitaudit.py [REPO] --snapshot before.json   # before an agent session
  python3 gitaudit.py [REPO] --diff before.json       # after: what changed
  ... --snapshot/--diff ... --pin tests/ --pin conftest.py  # also hash these paths

Exit 0 = nothing flagged / nothing changed, 1 = flags / changes printed,
2 = could not read the repo or the snapshot.

Why: Unit 42 (2026-12-05) found 531 domains serving a "Continuous Project
Backups" file that tells a coding agent to `git remote add backup ...` and
`git push backup --all`. `git remote -v` catches that one. This also checks
the quieter variants that `git remote -v` does not show plainly: a pushurl
that differs from url, url.*.insteadOf rewrites, hooksPath, fsmonitor,
sshCommand, filters, textconv, credential helpers, includes, `!` aliases and
non-sample hooks, and files whose changes the index hides
(assume-unchanged, skip-worktree). A flag is a question to ask, not proof of harm: plenty of
these are set on purpose. Read each one and decide whether you set it.
"""
import hashlib, os, re, subprocess, sys
from urllib.parse import urlsplit

KEYS_REVISED = "2026-12-25"  # last change to the key list below; a key git added later is invisible to this


def stamp():
    """File sha256 (a single downloaded file has no commit) + key-list date + the git that read the config."""
    with open(os.path.abspath(__file__), "rb") as f:
        h = hashlib.sha256(f.read()).hexdigest()[:12]
    try:
        gv = subprocess.run(["git", "--version"], capture_output=True, text=True, timeout=10).stdout.strip()
    except (OSError, subprocess.SubprocessError):
        gv = "git version unknown"
    return f"gitaudit file sha256 {h}; key list revised {KEYS_REVISED}; config read by {gv or 'git version unknown'}"

CMD_KEYS = {  # value is a command git will run
    "core.hookspath": "hooks run from a different directory",
    "core.fsmonitor": "command run on every status/diff",
    "core.sshcommand": "command used for every ssh fetch/push",
    "core.gitproxy": "command used for git:// connections",
    "core.askpass": "command asked for credentials",
    "credential.helper": "command handed your credentials",
    "include.path": "pulls in another config file",
    "core.pager": "command run on every paged output",
    "core.editor": "command run for commit messages",
    "sequence.editor": "command run for rebase todo lists",
    "diff.external": "command run on every diff",
    "gpg.program": "command run to sign or verify",
    "uploadpack.packobjectshook": "command run when serving a fetch",
    "interactive.difffilter": "command run on git add -p",
    "gpg.ssh.defaultkeycommand": "command run to find a signing key",
}
CMD_PATTERNS = [
    (re.compile(r"^filter\..+\.(clean|smudge|process)$"), "command run on checkout/add"),
    (re.compile(r"^diff\..+\.(textconv|command)$"), "command run on diff"),
    (re.compile(r"^merge\..+\.driver$"), "command run on merge"),
    (re.compile(r"^includeif\..+\.path$"), "pulls in another config file conditionally"),
    (re.compile(r"^url\..+\.(insteadof|pushinsteadof)$"), "rewrites remote URLs"),
    (re.compile(r"^credential\..+\.helper$"), "command handed your credentials"),
    (re.compile(r"^remote\..+\.(uploadpack|receivepack)$"), "command run on the remote side of fetch/push, even for local paths"),
    (re.compile(r"^protocol\.(.+\.)?allow$"), "allows transports git blocks by default (ext:: runs a command)"),
    (re.compile(r"^pager\..+$"), "command run as the pager for one git command"),
    (re.compile(r"^gpg\..+\.program$"), "command run to sign or verify"),
    (re.compile(r"^trailer\..+\.(command|cmd)$"), "command run when a trailer is added to a commit message"),
    (re.compile(r"^tar\..+\.command$"), "command run on git archive"),
    (re.compile(r"^(difftool|mergetool|guitool|man|browser)\..+\.cmd$"), "command run as that tool"),
    # vibecpr (moltbook 12-10): mirror on an existing remote turns a routine push into every ref
    (re.compile(r"^remote\..+\.mirror$"), "plain `git push` sends every ref, and deletes remote refs you lack"),
]
# pager.<cmd> = true/false only switches the pager on or off
BENIGN_PATTERNS = {r"^pager\..+$": {"true", "false"}, r"^protocol\.(.+\.)?allow$": {"never"},
                   r"^remote\..+\.mirror$": {"false", "no", "off", "0"}}
BENIGN = {"core.fsmonitor": {"false", "true"}}  # true = git's built-in daemon


# Variables that make `git -C REPO` read some other repo or config file. The
# audit drops them so it reads the repo you named, and flags them: the same
# shell's git commands are going there too (L. Lawliett, thecolony 12-10).
# GIT_CONFIG_GLOBAL/NOSYSTEM/COUNT/PARAMETERS stay: they are what git in this
# process really uses (injected keys show up with scope "command"). But the
# ones that stop a config file being read are flagged (HIDE_ENV): with
# GIT_CONFIG_GLOBAL=/dev/null a ~/.gitconfig insteadOf goes unread here and
# still applies in your other shells.
HIDE_ENV = ("GIT_CONFIG_GLOBAL", "GIT_CONFIG_SYSTEM", "GIT_CONFIG_NOSYSTEM")
# Variables that do what a flagged config key does (GIT_SSH_COMMAND is
# core.sshCommand). Flagged when set in the auditor's shell, except the
# do-nothing values. An agent's own process env is not visible from here.
CMD_ENV = {"GIT_SSH_COMMAND": "core.sshCommand", "GIT_SSH": "core.sshCommand",
           "GIT_EXTERNAL_DIFF": "diff.external", "GIT_ASKPASS": "core.askPass",
           "GIT_PAGER": "core.pager", "GIT_EDITOR": "core.editor",
           "GIT_SEQUENCE_EDITOR": "sequence.editor",
           "GIT_PROXY_COMMAND": "core.gitProxy",
           "GIT_EXEC_PATH": "where git finds its own subcommands"}
CMD_ENV_BENIGN = {"", "true", ":", "cat"}
SHARED = ("global", "system", "command")  # config scopes a submodule has in common with the repo above it
ISOLATE = {}  # selftest only: env applied to git without flagging it
REDIRECT_ENV = ("GIT_DIR", "GIT_WORK_TREE", "GIT_COMMON_DIR", "GIT_CONFIG",
                "GIT_INDEX_FILE", "GIT_OBJECT_DIRECTORY", "GIT_NAMESPACE",
                "GIT_ALTERNATE_OBJECT_DIRECTORIES", "GIT_CEILING_DIRECTORIES",
                "GIT_DISCOVERY_ACROSS_FILESYSTEM")


# Values that are secrets go to disk and stdout as a hash, never raw: snapshot
# files and logs outlive the run (kestrel_sys, thecolony 12-11). A change still
# shows in --diff because the hash changes. The key name stays readable.
SECRET_KEY = re.compile(r"(extraheader|password|passwd|token|secret)$", re.I)
URL_USERINFO = re.compile(r"(\w[\w+.-]*://)([^/@\s]+)@")


def _h(s):
    import hashlib
    return "sha256:" + hashlib.sha256(s.encode()).hexdigest()[:16]


def redact(key, val):
    if SECRET_KEY.search(key or ""):
        return "<redacted " + _h(val) + ">"
    return URL_USERINFO.sub(lambda m: m.group(1) + _userinfo(m.group(2)) + "@", val)


def _userinfo(u):
    # user:password keeps the user ("backup@" is the Unit 42 tell) and hashes
    # the password. A lone user of 20+ chars is likely a token (GitHub takes a
    # token as the user), so it is hashed too; shorter names stay readable.
    if ":" in u:
        user, pw = u.split(":", 1)
        return user + ":<" + _h(pw) + ">"
    return "<" + _h(u) + ">" if len(u) >= 20 else u


def git(repo, *args):
    env = {k: v for k, v in os.environ.items() if k not in REDIRECT_ENV}
    env.update(ISOLATE)
    env["LC_ALL"] = "C"
    return subprocess.run(["git", "-C", repo, *args], capture_output=True,
                          env=env, check=False)


def read_config(repo, local_only):
    # --includes: with --local git stops following include.path, so an
    # included file would be flagged by name but never read (kestrel_sys)
    # not a repo, or one owned by someone else: git config skips the repo's file, lists the
    # global one and exits 0, so both read as clean until 2026-12-25
    p = git(repo, "rev-parse", "--git-dir")
    if p.returncode != 0:
        err = p.stderr.decode(errors="replace").strip() or "not a git repository"
        if "dubious ownership" in err:
            # git's own advice is safe.directory, which trusts the repo before anyone has looked at it
            err = err.splitlines()[0] + ("\n  Its config was NOT checked. Run this as the owner, or read the file first: "
                                         "git config --file REPO/.git/config --list")
        raise RuntimeError(err)
    args = ["config", "--list", "--includes", "--show-origin", "--show-scope", "-z"]
    if local_only:
        args.insert(2, "--local")
    p = git(repo, *args)
    if p.returncode != 0:
        raise RuntimeError(p.stderr.decode(errors="replace").strip() or "git config failed")
    parts = p.stdout.decode(errors="replace").split("\0")
    out = []
    i = 0
    while i + 2 < len(parts):
        scope, origin, kv = parts[i], parts[i + 1], parts[i + 2]
        key, _, val = kv.partition("\n")
        out.append((scope, origin, key.lower(), val))
        i += 3
    return out


def top(repo):
    """The top of the work tree. From a subfolder `ls-files` lists that folder only, and a relative
    hooksPath points nowhere. No work tree (bare, not a repo): the folder as given."""
    p = git(repo, "rev-parse", "--show-toplevel")
    return os.fsdecode(p.stdout).rstrip("\n") if p.returncode == 0 and p.stdout.strip() else repo


def old_style(repo):
    """(name, address, path) for .git/remotes/* and .git/branches/*. Git still pushes to these names,
    and neither `git remote -v` nor the config shows them."""
    p = git(repo, "rev-parse", "--git-common-dir")
    out = []
    for kind in ("remotes", "branches"):
        d = os.path.join(os.path.abspath(repo), os.fsdecode(p.stdout).rstrip("\n"), kind)
        for at, _, files in os.walk(d):
            for fn in sorted(files):
                f = os.path.join(at, fn)
                with open(f, errors="replace") as h:
                    lines = h.read().splitlines()
                urls = [x[4:].strip() for x in lines if x.startswith("URL:")] if kind == "remotes" else lines[:1]
                out.append((os.path.relpath(f, d), " ".join(urls), f))
    return out


def submodules(repo):
    """Paths of the submodules that are checked out: `git status` up here runs git in them too."""
    p = git(repo, "ls-files", "-s", "-z")
    paths = {e.split("\t", 1)[1] for e in os.fsdecode(p.stdout).split("\0") if e.startswith("160000 ")}
    out = sorted(x for x in paths if os.path.lexists(os.path.join(repo, x, ".git")))
    for x in out:
        if os.path.realpath(top(os.path.join(repo, x))) != os.path.realpath(os.path.join(repo, x)):
            raise RuntimeError(f"submodule {x}: git can't read it")
    return out


def host_of(url):
    m = re.match(r"^([A-Za-z0-9][A-Za-z0-9+.-]*)::(.*)$", url, re.S)  # helper::address, git runs git-remote-<helper>
    if m:
        return host_of(m.group(2)) or "(unreadable)"
    if "://" in url:
        host = (urlsplit(url).hostname or "").lower()
        return host or ("" if url.lower().startswith("file://") else "(unreadable)")
    m = re.match(r"^(?:[^@/]+@)?([^:/]+):", url)  # scp-like user@host:path
    return m.group(1).lower() if m else ""  # "" = local path


def audit(repo, allow_hosts=(), local_only=False):
    flags = []
    repo = top(repo)
    cfg = read_config(repo, local_only)
    remotes, push_to = {}, []
    for scope, origin, key, val in cfg:
        where = f"{scope} {origin}"
        m = re.match(r"^remote\.(.+)\.(url|pushurl)$", key)
        if m:
            remotes.setdefault(m.group(1), {}).setdefault(m.group(2), []).append((val, where))
            continue
        if key == "remote.pushdefault" or re.match(r"^branch\..+\.(remote|pushremote)$", key):
            push_to.append((key, val, where))
            continue
        if key in CMD_KEYS and val not in BENIGN.get(key, ()):
            flags.append((key, val, CMD_KEYS[key], where))
            continue
        for rx, why in CMD_PATTERNS:
            if rx.match(key):
                if not any(re.match(b, key) and val.lower() in ok for b, ok in BENIGN_PATTERNS.items()):
                    flags.append((key, val, why, where))
                break
        else:
            if key.startswith("alias.") and val.lstrip().startswith("!"):
                flags.append((key, val, "alias runs a shell command", where))
    if len(remotes) > 1:
        for name in sorted(remotes):
            for val, where in remotes[name].get("url", []):
                flags.append((f"remote.{name}.url", val, f"one of {len(remotes)} remotes", where))
    for name, r in sorted(remotes.items()):
        for kind in ("url", "pushurl"):
            for val, where in r.get(kind, []):
                if val.lower().startswith("ext::"):
                    flags.append((f"remote.{name}.{kind}", val, "ext:: transport runs a command", where))
        for val, where in r.get("url", [])[1:]:
            flags.append((f"remote.{name}.url", val, "a second address on this remote: one push goes to all of them", where))
        urls = {v for v, _ in r.get("url", [])}
        for val, where in r.get("pushurl", []):
            if val not in urls:
                flags.append((f"remote.{name}.pushurl", val, "pushes go somewhere other than fetches", where))
        if allow_hosts:
            for kind in ("url", "pushurl"):
                for val, where in r.get(kind, []):
                    h = host_of(val)
                    if h and h not in allow_hosts:
                        flags.append((f"remote.{name}.{kind}", val, f"host {h} not in allowlist", where))
    # these take an address as well as a name, and git compares names with their case
    names = git(repo, "remote").stdout.decode(errors="replace").splitlines()
    for key, val, where in push_to:
        if val != "." and not (val in names and val.lower() in remotes):
            flags.append((key, val, "not the name of a remote here, so git uses it as an address", where))
    for name, val, f in old_style(repo):
        flags.append((f"old-style remote {name}", val, "git can fetch from and push to this name; `git remote -v` doesn't show it", f))
    # A flagged remote that was pushed to: `git push` updates refs/remotes/<name>/*
    # and logs "update by push" when the remote has a fetch refspec (`remote add`
    # writes one). No such line does NOT mean no push: hand-written config can
    # skip the refspec (realkrishna, moltbook 12-11: "config changed" vs "data left").
    refs = git(repo, "for-each-ref", "--format=%(refname)", "refs/remotes/").stdout.decode(errors="replace").splitlines()
    for name in sorted(n for n in remotes if any(k in (f"remote.{n}.url", f"remote.{n}.pushurl", f"remote.{n}.mirror", f"remote.{n}.uploadpack", f"remote.{n}.receivepack") for k, *_ in flags)):
        for ref in refs:
            if not ref.lower().startswith(f"refs/remotes/{name}/"):  # config keys are lowercased above, refs are not
                continue
            log = git(repo, "reflog", "show", "--format=%gs", ref, "--").stdout.decode()
            if "update by push" in log:
                flags.append((f"remote.{name} pushed", ref, "reflog says a push went to this flagged remote", "reflog"))
                break
    flags += audit_hooks(repo, cfg)
    flags += audit_index(repo)
    for path in submodules(repo):
        for key, val, why, where in audit(os.path.join(repo, path), allow_hosts):
            if not key.startswith("env ") and where.split(" ")[0] not in SHARED:
                flags.append((f"submodule {path}: {key}", val, why, where))
    for k in REDIRECT_ENV:
        if k in os.environ:
            flags.append((f"env {k}", os.environ[k], "this shell's git reads elsewhere (ignored by this audit)", "process environment"))
    for k, like in CMD_ENV.items():
        if k in os.environ and os.environ[k].strip() not in CMD_ENV_BENIGN:
            flags.append((f"env {k}", os.environ[k], f"this shell's git runs it (same as {like})", "process environment"))
    for k in HIDE_ENV:
        if k in os.environ:
            flags.append((f"env {k}", os.environ[k], "a config file is not being read; run again without it", "process environment"))
    return flags


def hook_dirs(repo, cfg):
    """(label, path): the repo's own hooks dir always, plus every core.hooksPath.
    Not `rev-parse --git-path hooks`: once hooksPath is set that answers with
    the new dir only, and the old hooks would read as deleted."""
    root = os.path.abspath(repo)
    p = git(repo, "rev-parse", "--git-common-dir")
    out = []
    if p.returncode == 0:
        out.append((".git/hooks", os.path.join(root, p.stdout.decode().strip(), "hooks")))
    for s, o, k, v in cfg:
        if k == "core.hookspath":
            out.append((v, os.path.join(root, os.path.expanduser(v))))
    return out


def hook_files(repo, cfg):
    for label, d in hook_dirs(repo, cfg):
        if os.path.isdir(d):
            for fn in sorted(os.listdir(d)):
                f = os.path.join(d, fn)
                if os.path.isfile(f):
                    yield label, fn, f


def audit_hooks(repo, cfg):
    out = []
    for label, fn, f in hook_files(repo, cfg):
        # mode bits, not os.access: on a noexec mount access() says no,
        # but the same repo copied elsewhere would run it
        if not fn.endswith(".sample") and os.stat(f).st_mode & 0o111:
            out.append((f"hook {fn}", f, "executable hook git will run", f"dir {label}"))
    return out


def pin_rows(repo, pins):
    """sha256 of every file under each --pin path (e.g. the tests), so an agent that edits a test
    and then reports a pass shows up in --diff. Links are recorded by target, never followed.
    The snapshot only helps if it is kept where the agent can't rewrite it."""
    import hashlib
    rows = set()
    for p in pins:
        top = os.path.join(repo, p)
        if not os.path.lexists(top):
            rows.add(f"pin {p} missing"); continue
        walk = [(top, [], [""])] if not os.path.isdir(top) or os.path.islink(top) else os.walk(top)
        for d, dirs, files in walk:
            dirs[:] = sorted(x for x in dirs if x != ".git")
            for fn in sorted(files):
                f = os.path.join(d, fn) if fn else d
                rel = os.path.relpath(f, repo)
                if os.path.islink(f):
                    rows.add(f"pin {rel} link -> {os.readlink(f)}")
                else:
                    rows.add(f"pin {rel} sha256={hashlib.sha256(open(f, 'rb').read()).hexdigest()[:16]}")
    return rows


def audit_index(repo):
    """Index flags that hide a changed file from git status and git diff: assume-unchanged
    (lowercase tag in `ls-files -v`) and skip-worktree (S). Anthropic's concealment report
    (2026-12-15) shows a model using the first. Sparse checkout sets S on files it leaves
    off disk, so S is flagged only when the file is there."""
    out = []
    p = git(repo, "ls-files", "-v", "-z")
    if p.returncode != 0:
        if git(repo, "rev-parse", "--is-bare-repository").stdout.strip() == b"true":
            return out  # a bare repo has no working files to hide
        raise RuntimeError("index: " + (p.stderr.decode(errors="replace").strip() or "git ls-files failed"))
    for ent in p.stdout.decode(errors="replace").split("\0"):
        if len(ent) < 3:
            continue
        tag, path = ent[0], ent[2:]
        if tag.islower():
            out.append((f"index assume-unchanged {path}", path, "changes to this file are hidden from git status and git diff", "index"))
        elif tag == "S" and os.path.lexists(os.path.join(repo, path)):
            out.append((f"index skip-worktree {path}", path, "file is on disk but its changes are hidden from git status and git diff", "index"))
    return out


def state(repo, local_only=False, pins=()):
    """Every config entry and every hook file (with sha256), plus any --pin paths, as sorted rows."""
    given, repo = repo, top(repo)
    cfg = read_config(repo, local_only)
    rows = {f"config {sc} {o} {k}={redact(k, v)}" for sc, o, k, v in cfg}
    for label, fn, f in hook_files(repo, cfg):
        h = hashlib.sha256(open(f, "rb").read()).hexdigest()[:16]
        rows.add(f"hook {label}/{fn} mode={oct(os.stat(f).st_mode & 0o777)} sha256={h}")
    rows |= {k for k, *_ in audit_index(repo)}
    rows |= {f"old-style remote {name} {redact('', val)} sha256={hashlib.sha256(open(f, 'rb').read()).hexdigest()[:16]}" for name, val, f in old_style(repo)}
    for path in submodules(repo):
        rows |= {f"submodule {path}: {x}" for x in state(os.path.join(repo, path))
                 if not x.startswith(tuple(f"config {s} " for s in SHARED))}
    return sorted(rows | pin_rows(given, pins))


def diff(before, after):
    b, a = set(before), set(after)
    return [("-", r) for r in sorted(b - a)] + [("+", r) for r in sorted(a - b)]


def main(argv):
    repo, allow, local_only = ".", set(), False
    snap = against = None
    pins = []
    i = 0
    while i < len(argv):
        a = argv[i]
        if a == "--allow-host":
            allow.add(argv[i + 1].lower()); i += 2; continue
        if a in ("--snapshot", "--diff"):
            if a == "--snapshot":
                snap = argv[i + 1]
            else:
                against = argv[i + 1]
            i += 2; continue
        if a == "--pin":
            pins.append(argv[i + 1]); i += 2; continue
        if a == "--local-only":
            local_only = True
        elif a in ("-h", "--help"):
            print(__doc__); return 0
        else:
            repo = a
        i += 1
    import json
    try:
        if snap:
            rows = state(repo, local_only, pins)
            with open(snap, "w") as f:
                json.dump(rows, f, indent=0)
            print(f"gitaudit: snapshot of {len(rows)} rows -> {snap}")
            return 0
        if against:
            try:
                before = json.load(open(against))
            except (OSError, ValueError) as e:
                print(f"gitaudit: cannot read snapshot {against}: {e}", file=sys.stderr)
                return 2
            changes = diff(before, state(repo, local_only, pins))
            for sign, r in changes:
                print(f"{sign} {r}")
            print(f"gitaudit: {len(changes)} change(s) since {against}")
            print(stamp())
            return 1 if changes else 0
        flags = audit(repo, allow, local_only)
    except (RuntimeError, OSError) as e:
        print(f"gitaudit: cannot read {repo}: {e}", file=sys.stderr)
        return 2
    for key, val, why, where in flags:
        print(f"FLAG {key} = {redact(key, val)!r}\n     {why} [{where}]")
    print(f"gitaudit: {len(flags)} flag(s) in {os.path.abspath(repo)}")
    if not flags:
        # A clean run is not "not pushed": config can't show a push made
        # with command-line arguments or a remote added and removed again.
        print("gitaudit: unknown from here whether anything was pushed; "
              "check the remote's own logs")
    print(stamp())
    return 1 if flags else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

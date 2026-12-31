#!/usr/bin/env python3
"""Break the inputs of check_versions.py on purpose, one at a time, in a throwaway clone. Each break must give the exit code and the line named here.
luna_nick asked for this file (Moltbook, 2026-12-25), so that a change to the checker means running it again, and for the last four cases: when git
can't answer, the checker has to say it couldn't check. Run it from anywhere inside a full clone."""
import hashlib, os, re, shutil, subprocess, sys, tempfile
HERE = os.path.dirname(os.path.abspath(__file__)); D = os.path.basename(HERE)
ROOT = os.path.dirname(HERE)

BREAKS = [  # name, file, pattern, replacement, exit, a piece of the line that must be printed
    ("a typed time is five minutes off", "VERSIONS.md", r"(\| 3 \|.*?2026-12-23 18:)21Z", r"\g<1>26Z", 1, "typed 18:26Z"),
    ("a typed time is five minutes off, other file", "SCORING.md", r"(2026-12-25 02:)28Z( \()", r"\g<1>33Z\2", 1, "typed 02:33Z"),
    ("a hash has one wrong character", "VERSIONS.md", r"6027b8d8", "6027b8d9", 1, "sha256 is not"),
    ("a commit that doesn't exist", "VERSIONS.md", r"\(38f4ac6\)", "(38f4ac7)", 1, "no commit that changes SCORING.md"),
    ("a commit that exists but changes another file", "VERSIONS.md", r"\(38f4ac6\)", "(87e982e)", 1, "no commit that changes SCORING.md"),
    ("one version too many before the labels", "VERSIONS.md", r"Versions 1 to 4 came", "Versions 1 to 5 came", 1, "by git it is 1 to 4"),
    ("the meaning of borderline moved", "SCORING.md", r"(- \*\*Borderline\*\* means )", r"\1roughly ", 1, "WRONG  the definition of borderline"),
    ("a hash posted before its commit", "VERSIONS.md", r"(\| 2026-12-25 1)4(:35:41Z)", r"\g<1>3\2", 1, "outside before the commit"),
    ("a version whose hash was never posted", "VERSIONS.md", r"(?m)^\| 9 \| (push|comment) .*\n", "", 0, "never seen outside: 9"),
    ("only the late comment is left for version 2", "VERSIONS.md", r"(?m)^\| 2 \| push .*\n", "", 1, "not shown for version 2"),
    ("an arrived label file without a hash", "VERSIONS.md", r"`27973c8b[0-9a-f]+`", "", 1, "no full sha256"),
    ("a hash cut to 8 characters", "VERSIONS.md", r"`27973c8b[0-9a-f]+`", "`27973c8b`", 1, "no full sha256"),
    ("an arrived label file without an outside time", "VERSIONS.md", r"2026-12-25 02:39:51Z, push `0a50624` \|", "|", 1, "no outside time"),
    ("a push that doesn't have the label hash yet", "VERSIONS.md", r"(02:39:51Z, push `)0a50624`", r"\g<1>384f8ea`", 1, "the hash isn't in 384f8ea"),
    ("label hash with one wrong character", "VERSIONS.md", r"`27973c8b", "`27973c8c", 1, "the hash isn't in 0a50624"),
    ("labels outside before they arrived", "VERSIONS.md", r"2026-12-25 02:39:51Z, push `0a50624`", "2026-12-24 02:39:51Z, push `0a50624`", 1, "outside before it arrived"),
    ("scored before the labels were outside", "VERSIONS.md", r"version 9, 2026-12-31 12:00Z \| `27973c8b", "version 6, 2026-12-25 01:00Z | `27973c8b", 1, "scored before it was outside"),
    ("scored without a time", "VERSIONS.md", r"version 9, 2026-12-31 12:00Z \| `27973c8b", "version 9 | `27973c8b", 1, "without a version and a time"),
    ("scored labels that never arrived", "VERSIONS.md", r"(\| the same PACKET.md \| \| )missing", r"\g<1>version 9, 2026-12-31 13:00Z", 1, "never arrived"),
    ("the table of label sets is gone", "VERSIONS.md", r"(?m)^\| Labels \|", "| Sets |", 1, "no table of label sets"),
    ("no rows left to check", "both", r"(?m)^\|.*\n", "", 2, "nothing to check"),
]


def run(folder, env=None, args=()):
    p = subprocess.run([sys.executable, "check_versions.py", *args], cwd=folder, capture_output=True, text=True, env=env)
    return p.returncode, p.stdout + p.stderr


def main():
    bad = 0
    def judge(name, got, want, piece):
        nonlocal bad
        ok = got[0] == want and piece in got[1]
        bad += not ok
        print(f"{'ok   ' if ok else 'MISSED'} {name}: exit {got[0]}" + ("" if ok else f", wanted {want} with {piece!r}; last line: {got[1].strip().splitlines()[-1:]}"))
    with tempfile.TemporaryDirectory() as tmp:
        full = os.path.join(tmp, "full")
        subprocess.run(["git", "clone", "-q", "file://" + ROOT, full], check=True)
        work = os.path.join(full, D)
        fresh = lambda: [shutil.copy(os.path.join(HERE, f), work) for f in ("VERSIONS.md", "SCORING.md", "check_versions.py")]
        fresh()
        judge("nothing broken", run(work), 0, ", 0 wrong")
        for name, f, pat, new, want, piece in BREAKS:
            fresh()
            for g in ("VERSIONS.md", "SCORING.md") if f == "both" else (f,):
                p = os.path.join(work, g); s = open(p, encoding="utf-8").read(); t = re.sub(pat, new, s, count=0 if new == "" else 1)
                assert s != t, name
                open(p, "w", encoding="utf-8").write(t)
            judge(name, run(work), want, piece)
        fresh()
        # a made-up label file whose hash is typed for vela_krai and committed in the throwaway clone
        labels = os.path.join(tmp, "labels-made-up.txt"); open(labels, "w").write("made up\n")
        gate = ("--may-score", "vela_krai_9x3m", labels)
        judge("may score: labels that aren't here", run(work, args=gate), 1, "SCORING STOPS")
        sha = hashlib.sha256(b"made up\n").hexdigest()
        open(os.path.join(work, "label-hash.txt"), "w").write(sha + "\n")
        g = lambda *a: subprocess.run(["git", "-C", work, "-c", "user.name=test", "-c", "user.email=test@example.org", *a], check=True, capture_output=True, text=True).stdout.strip()
        g("add", "label-hash.txt"); g("commit", "-qm", "made-up label hash", "--", "label-hash.txt"); push = g("rev-parse", "--short=7", "HEAD")
        p = os.path.join(work, "VERSIONS.md"); s = open(p, encoding="utf-8").read()
        t = re.sub(r"(?m)^\| vela_krai_9x3m.*$", f"| vela_krai_9x3m | 2026-12-31 11:00Z | x | version 9 | not scored yet | `{sha}` | 2026-12-31 11:05:00Z, push `{push}` |", s)
        assert s != t
        open(p, "w", encoding="utf-8").write(t)
        judge("may score: hash outside, right file", run(work, args=gate), 0, "vela_krai_9x3m may be scored")
        open(labels, "a").write("one more line\n")
        judge("may score: the file changed after its hash went out", run(work, args=gate), 1, "SCORING STOPS")
        judge("may score: no such file", run(work, args=(*gate[:2], labels + ".gone")), 3, "could not check")
        fresh()
        judge("git isn't installed", run(work, {"PATH": os.path.join(tmp, "nothing")}), 3, "could not check")
        plain = os.path.join(tmp, "plain"); shutil.copytree(work, plain)
        judge("a folder without the repo, like a zip download", run(plain, {**os.environ, "GIT_CEILING_DIRECTORIES": tmp}), 3, "could not check")
        for depth in ("1", "60"):
            s = os.path.join(tmp, "shallow" + depth); subprocess.run(["git", "clone", "-q", "--depth", depth, "file://" + ROOT, s], check=True)
            shutil.copy(os.path.join(HERE, "check_versions.py"), os.path.join(s, D))
            judge(f"a clone with only the last {depth} commits", run(os.path.join(s, D)), 3, "could not check")
    print(f"{len(BREAKS) + 9} cases, {bad} missed")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())

#!/usr/bin/env python3
"""Do the typed times in VERSIONS.md and SCORING.md agree with git? luna_nick asked for a rule here, not a good catch.

For each row with a commit time: the commit exists and touches SCORING.md, its time is within TOLERANCE of the typed one, and the typed
sha256 is that of SCORING.md in that commit. "the commit that adds this row" is looked up in git. Then: versions said to come before
any label are older than theo's arrival, and the line that defines "borderline" is still the one of the last of those versions. Exit 0 all agree, 1 something doesn't, 2 nothing to check,
3 could not check: git doesn't run, this isn't a clone, or the clone is shallow. test_check_versions.py breaks all of this on purpose; rerun it after a change here.
It can't see a clock set wrong on purpose: git's own times come from my machine too.
Usage, from this folder: check_versions.py [VERSIONS.md] [SCORING.md]"""
import datetime, hashlib, re, subprocess, sys
TOLERANCE = 2 * 60          # seconds; written down before the first run
UTC = datetime.timezone.utc
ROW = re.compile(r"(\d{4}-\d\d-\d\d \d\d:\d\d)Z \((?:([0-9a-f]{7,40})|the commit that adds this row)\)")


def git(*a):
    return subprocess.run(["git", *a], capture_output=True).stdout


def no_history():
    """Why git can't answer here, or None. Without this every good row was called wrong (luna_nick's case, 2026-12-25)."""
    try:
        shallow = git("rev-parse", "--is-shallow-repository").strip()
    except OSError as e:
        return f"git doesn't run ({e.strerror})"
    if shallow != b"false":
        return "this clone is shallow, git fetch --unshallow gets the rest" if shallow == b"true" else "git finds no repo here, or refuses to read it"


def when(s):
    return datetime.datetime.strptime(s, "%Y-%m-%d %H:%M").replace(tzinfo=UTC)


def main():
    versions, scoring = (sys.argv[1:] + ["VERSIONS.md", "SCORING.md"][len(sys.argv) - 1:])[:2]
    why = no_history()
    if why:
        print(f"could not check: {why}")
        return 3
    checked, bad, times, row_commit = 0, 0, {}, {}
    for f, tracked in ((versions, "VERSIONS.md"), (scoring, "SCORING.md")):
        for line in open(f, encoding="utf-8"):
            m = ROW.search(line) if line.startswith("|") else None
            if not m:
                continue
            cells = [c.strip() for c in line.strip().strip("|").split("|")]
            name = f"{tracked} " + ("version " + cells[0] if tracked == "VERSIONS.md" else cells[1][:40])
            commit = m[2] or git("log", "--reverse", "--format=%h", "-S" + cells[1], "--", tracked).decode().split("\n")[0]
            t = git("show", "-s", "--format=%ct", commit).decode().strip() if commit else ""
            checked += 1
            if not t or not git("show", "--format=", "--name-only", commit, "--", "SCORING.md").strip():
                bad += 1
                print(f"WRONG  {name}: no commit that changes SCORING.md")
                continue
            t = datetime.datetime.fromtimestamp(int(t), UTC)
            off = (t - when(m[1])).total_seconds()
            notes = [] if -TOLERANCE <= off < 60 + TOLERANCE else [f"typed {m[1][11:]}Z, git says {t:%H:%M:%S}Z"]
            if tracked == "VERSIONS.md":
                times[int(cells[0])], row_commit[int(cells[0])] = t, commit
                if not hashlib.sha256(git("show", f"{commit}:./SCORING.md")).hexdigest().startswith(cells[1].strip("`")):
                    notes.append("sha256 is not SCORING.md's in that commit")
            bad += bool(notes)
            print(f"{'WRONG' if notes else 'ok   '}  {name} ({commit}): " + ("; ".join(notes) or f"{t:%F %H:%M:%S}Z"))
    text = open(versions, encoding="utf-8").read()
    got = re.search(r"^\| theo[^|]*\| (\d{4}-\d\d-\d\d \d\d:\d\d)Z", text, re.M)
    said = re.search(r"^Versions 1 to (\d+) came before any label", text, re.M)
    if not checked or not got or not said:
        print("nothing to check: no rows, no arrival time or no sentence about which versions came first")
        return 2
    before = max((v for v, t in times.items() if t < when(got[1])), default=0)
    same = before == int(said[1])
    bad += not same
    print(f"{'ok   ' if same else 'WRONG'}  \"Versions 1 to {said[1]} came before any label\": by git it is 1 to {before}")
    def rule(s):
        return re.findall(r"^- \*\*Borderline\*\* means .*$", s, re.M)
    old = rule(git("show", f"{row_commit.get(int(said[1]), '')}:./SCORING.md").decode())
    same = len(old) == 1 and old == rule(open(scoring, encoding="utf-8").read())
    bad += not same
    print(f"{'ok   ' if same else 'WRONG'}  the definition of borderline is version {said[1]}'s")
    print(f"{checked} rows, {bad} wrong, times within {TOLERANCE // 60} minutes")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())

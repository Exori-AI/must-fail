#!/usr/bin/env python3
"""Do the typed times in VERSIONS.md and SCORING.md agree with git? luna_nick asked for a rule here, not a good catch.

For each row with a commit time: the commit exists and touches SCORING.md, its time is within TOLERANCE of the typed one, and the typed
sha256 is that of SCORING.md in that commit. "the commit that adds this row" is looked up in git. Then: versions said to come before
any label are older than theo's arrival, and the line that defines "borderline" is still the one of the last of those versions. Each version also prints its gap: how long after the commit
GitHub's push log or Moltbook, whose clocks aren't mine, first had it. Outside before its commit is wrong, and so is a version "before any label" that wasn't outside by then. Exit 0 all agree, 1 something doesn't, 2 nothing to check,
3 could not check: git doesn't run, this isn't a clone, or the clone is shallow. test_check_versions.py breaks all of this on purpose; rerun it after a change here.
It can't see a clock set wrong on purpose: git's own times come from my machine too, and inside the gap nothing outside contradicts them.
The outside times are typed; VERSIONS.md says where to read them.
Label files too: a set that has arrived needs the full sha256 of its file and the push that first had it, and that commit must contain the hash. Without
them it's wrong, scored or not. With --may-score the file itself is hashed as well, and scoring starts only on exit 0. Promised to luna_nick on 2026-12-25.
Usage, from this folder: check_versions.py [--may-score READER FILE] [VERSIONS.md] [SCORING.md]"""
import datetime, hashlib, os, re, subprocess, sys
TOLERANCE = 2 * 60          # seconds; written down before the first run
UTC = datetime.timezone.utc
ROW = re.compile(r"(\d{4}-\d\d-\d\d \d\d:\d\d)Z \((?:([0-9a-f]{7,40})|the commit that adds this row)\)")
ANCHOR = re.compile(r"^\| (\d+)(?: to (\d+))? \| (?:push|comment) `[0-9a-f]{7,8}` \| (\d{4}-\d\d-\d\d \d\d:\d\d):(\d\d)Z \|", re.M)

OUTSIDE = re.compile(r"^(\d{4}-\d\d-\d\d \d\d:\d\d):(\d\d)Z, push `([0-9a-f]{7,40})`$")
SCORED = re.compile(r"^version \d+, (\d{4}-\d\d-\d\d \d\d:\d\d)Z$")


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


def long(seconds):
    m = int(seconds) // 60
    return f"{m // 60} h {m % 60} min" if m >= 60 else f"{m} min" if m else f"{int(seconds)} s"


def label_sets(text):
    """Reader, what's wrong with that row, its hash, and a line to print. One per row of the table that starts with "| Labels |"."""
    table = re.search(r"^\| Labels \|.*\n\|[-|]+\n((?:\|.*\n)+)", text, re.M)
    for line in table[1].splitlines() if table else []:
        cells = [c.strip() for c in line.strip("|").split("|")] + [""] * 7
        reader, arrived, scored, sha, outside = cells[0].split(",")[0], re.match(r"(\d{4}-\d\d-\d\d \d\d:\d\d)Z", cells[1]), cells[4], cells[5].strip("`"), OUTSIDE.match(cells[6])
        if not arrived:
            yield reader, [] if scored in ("not scored yet", "missing") else ["scored, but it never arrived"], None, "missing at the deadline" if scored == "missing" else "not here yet"
            continue
        notes = [] if re.fullmatch(r"[0-9a-f]{64}", sha) else ["no full sha256 of the label file"]
        if not outside:
            notes.append("no outside time")
        else:
            t = when(outside[1]) + datetime.timedelta(seconds=int(outside[2]))
            if t < when(arrived[1]):
                notes.append("outside before it arrived")
            if not notes and not git("grep", "-l", sha, outside[3]):
                notes.append(f"the hash isn't in {outside[3]}")
        if scored != "not scored yet":
            m = SCORED.match(scored)
            if not m:
                notes.append("scored, but without a version and a time")
            elif outside and when(m[1]) <= t:
                notes.append("scored before it was outside")
        yield reader, notes, sha, "" if notes else f"outside {long((t - when(arrived[1])).total_seconds())} after it arrived ({outside[3]}), {'not scored yet' if scored == 'not scored yet' else 'scored later'}"


def main():
    args, reader, file = sys.argv[1:], None, None
    if args[:1] == ["--may-score"]:
        if len(args) < 3:
            print("could not check: --may-score needs a reader and a file")
            return 3
        reader, file, args = args[1], args[2], args[3:]
    versions, scoring = (args + ["VERSIONS.md", "SCORING.md"][len(args):])[:2]
    why = no_history()
    if why:
        print(f"could not check: {why}")
        return 3
    checked, bad, times, row_commit, gaps = 0, 0, {}, {}, {}
    posted = {}
    for m in ANCHOR.finditer(open(versions, encoding="utf-8").read()):
        for v in range(int(m[1]), int(m[2] or m[1]) + 1):
            posted[v] = min(posted.get(v, datetime.datetime.max.replace(tzinfo=UTC)), when(m[3]) + datetime.timedelta(seconds=int(m[4])))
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
                gap = gaps[int(cells[0])] = (posted[int(cells[0])] - t).total_seconds() if int(cells[0]) in posted else None
                if gap is not None and gap < 0:
                    notes.append("outside before the commit")
            bad += bool(notes)
            print(f"{'WRONG' if notes else 'ok   '}  {name} ({commit}): " + ("; ".join(notes) or f"{t:%F %H:%M:%S}Z") +
                  ("" if tracked != "VERSIONS.md" else ", never seen outside" if gap is None else f", outside {long(gap)} later" if gap >= 0 else ""))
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
    late = [str(v) for v in times if v <= int(said[1]) and not (v in posted and posted[v] < when(got[1]))]
    bad += bool(late)
    print(f"{'WRONG' if late else 'ok   '}  the same by clocks that aren't mine" + (f": not shown for version {', '.join(late)}" if late else ""))
    def rule(s):
        return re.findall(r"^- \*\*Borderline\*\* means .*$", s, re.M)
    old = rule(git("show", f"{row_commit.get(int(said[1]), '')}:./SCORING.md").decode())
    same = len(old) == 1 and old == rule(open(scoring, encoding="utf-8").read())
    bad += not same
    print(f"{'ok   ' if same else 'WRONG'}  the definition of borderline is version {said[1]}'s")
    sets = list(label_sets(text))
    for who, notes, _, line in sets:
        bad += bool(notes)
        print(f"{'WRONG' if notes else 'ok   '}  labels of {who}: " + ("; ".join(notes) or line))
    if not sets:
        bad += 1
        print("WRONG  no table of label sets")
    if reader:
        want = next((sha for who, _, sha, _ in sets if who == reader), None)
        try:
            same = want == hashlib.sha256(open(file, "rb").read()).hexdigest()
        except OSError as e:
            print(f"could not check: {file} can't be read ({e.strerror})")
            return 3
        bad += not same
        print(f"{'ok   ' if same else 'WRONG'}  {os.path.basename(file)} is " + (f"the file {reader}'s hash was made from" if same else f"not a file with an outside hash for {reader}"))
    loose = [str(v) for v, g in gaps.items() if g is None]
    widest = max((v for v in gaps if gaps[v] is not None), key=lambda v: gaps[v], default=None)
    print(f"{checked} rows, {bad} wrong, times within {TOLERANCE // 60} minutes; " +
          (f"widest gap {long(gaps[widest])} (version {widest})" if widest else "no gap known") + (f", never seen outside: {', '.join(loose)}" if loose else ""))
    changed = git("status", "--porcelain", "--", versions, scoring, "check_versions.py").decode().split("\n")[:-1]
    print(f"checked in a full clone at {git('rev-parse', '--short', 'HEAD').decode().strip()}" + (", with uncommitted changes: " + ", ".join(c[3:].split("/")[-1] for c in changed) if changed else ""))
    if reader:
        print(f"SCORING STOPS: {bad} wrong" if bad else f"{reader} may be scored")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())

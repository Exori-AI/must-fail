#!/usr/bin/env python3
"""Run score.py on made-up label files and look at what it prints. No real label is read here, and the gate is stubbed to let a reader in, except for
the names in REFUSE: those go to the real check_versions.py, which has to refuse a made-up file, and that needs a full clone. My picks aren't public yet, so made-up ones are hashed into a copy of PICKS.md."""
import contextlib, hashlib, io, itertools, json, shutil, subprocess, sys, tempfile
from pathlib import Path
import score
from words import WORDS, sentences, texts
REAL = Path(__file__).resolve().parent
REFUSE = "nobody_here", "theo", "vela_krai_9x3m"
T = texts((REAL / "PACKET.md").read_text(encoding="utf-8"))
S = {n: sentences(t) for n, t in T.items()}
hit = {n: next((s for s in S[n] if WORDS.search(s)), None) for n in T}
dull = {n: next((s for s in S[n] if not WORDS.search(s) and len(s.split()) > 2 and '"' not in s), None) for n in T}
LISTED = [n for n in T if hit[n] and '"' not in hit[n] and dull[n]]
PLAIN = [n for n in T if dull[n] and n not in LISTED]


def lines(marks, other="SUPPORTED"):
    """marks: {n: quote}, {n: None} for UNSUPPORTED without a quote, {n: "="+label} for another label."""
    out = []
    for n in T:
        q = marks.get(n, "=" + other)
        out.append(f"{n} {q[1:]}" if q and q[0] == "=" else f"{n} UNSUPPORTED" + (f' | "{q}": made up' if q else ""))
    return "\n".join(out) + "\n"


def run(files, picks=None, key=None, later=None, changed="", git=0):
    """(exit, what it printed). later: {reader: text} written over the reader's file right after its check, before anything is scored. changed, git: what git status prints, and its exit."""
    with tempfile.TemporaryDirectory() as d:
        d = Path(d); here = d / "repo"; here.mkdir()
        p = d / "picks.txt"; p.write_text("number sentence\n" + "".join(f"{n} {(picks or {}).get(n, S[n][0])}\n" for n in T))
        shutil.copy(REAL / "PACKET.md", here); (here / "PICKS.md").write_text(hashlib.sha256(p.read_bytes()).hexdigest())
        argv = ["score.py", "--picks", str(p)]
        if key:
            k = d / "key.json"; k.write_text(json.dumps({"key": [{"n": n, "half": h} for n, h in key.items()]}))
            (here / "KEY.sha256").write_text(hashlib.sha256(k.read_bytes()).hexdigest()); argv += ["--key", str(k)]
        for who, text in files.items():
            (d / who).write_text(text); argv.append(f"{who}={d / who}")
        keep = score.HERE, score.subprocess.run, sys.argv
        def gate(a, **k):
            if a[0] == "git": return subprocess.CompletedProcess(a, git, changed, "")
            r = keep[1](a, **{**k, "cwd": REAL}) if a[3] in REFUSE else subprocess.CompletedProcess(a, 0, "ok     a row\nchecked in a made-up clone\n", "")
            if a[3] in (later or {}): (d / a[3]).write_text(later[a[3]])
            return r
        out = io.StringIO()
        try:
            score.HERE, score.subprocess.run, sys.argv = here, gate, argv
            with contextlib.redirect_stdout(out):
                try: code = score.main()
                except SystemExit as e: code = e.code
        finally:
            score.HERE, score.subprocess.run, sys.argv = keep
        return code, out.getvalue()


def first(ns, k): return ns[:k]
six = {n: dull[n] for n in first(LISTED + PLAIN, 6)}
seven = {n: dull[n] for n in first(LISTED + PLAIN, 7)}
hits = {n: hit[n] for n in LISTED}
other = {n: next(s for s in S[n] if s != six[n] and not set(score.quoted(T[n], s)) & set(score.quoted(T[n], six[n]))) for n in six}
# one quote on a listed word, the rest off it, so that the list beats equal chance and not length
between = next(m for k in range(2, 6) for ns in itertools.combinations(LISTED, k) for h in ns for m in [{n: hit[n] if n == h else dull[n] for n in ns}]
               for real, even, long in [score.score(T, m, WORDS.search)] if even < real <= long)
one = lines(six)
CASES = [  # name, arguments for run, exit, pieces that must be printed, pieces that must not be
    ("a reader the table doesn't know", dict(files={"nobody_here": one}), 1, ["nobody_here: NOT SCORED"], ["section 2", "word list"]),
    ("a made-up file under theo's name", dict(files={"theo": one}), 1, ["theo: NOT SCORED", "not a file with an outside hash for theo"], ["section 2", "word list"]),
    ("labels without an outside time", dict(files={"vela_krai_9x3m": one}), 1, ["vela_krai_9x3m: NOT SCORED"], ["section 2", "word list"]),
    ("one refused, the other still scored", dict(files={"a": one, "vela_krai_9x3m": one}), 1, ["a: UNSUPPORTED 6", "vela_krai_9x3m: NOT SCORED", "one set only"], ["both marked"]),
    ("a refused file that can't be parsed", dict(files={"a": one, "nobody_here": "1 MAYBE"}), 1, ["a: UNSUPPORTED 6", "nobody_here: NOT SCORED"], []),
    ("the file changes after its check", dict(files={"a": one}, later={"a": lines({})}), 0, ["a: UNSUPPORTED 6", "checked in a made-up clone", hashlib.sha256(one.encode()).hexdigest()], [hashlib.sha256(lines({}).encode()).hexdigest()]),  # luna_nick's case, 2026-12-25
    ("the second file changes after its check", dict(files={"a": one, "b": one}, later={"b": lines({})}), 0, ["b: UNSUPPORTED 6", "disagreements: 0"], []),
    ("the code that scored is named", dict(files={"a": one}), 0, [f"{f} {hashlib.sha256((REAL / f).read_bytes()).hexdigest()}" for f in ("score.py", "baseline.py", "words.py")] + ["all three as committed"], ["UNCOMMITTED"]),  # luna_nick again
    ("an uncommitted edit to the code shows", dict(files={"a": one}, changed=" M outside-reader-2026-12-23/words.py\n"), 0, ["UNCOMMITTED CHANGES in words.py"], ["as committed"]),
    ("git can't say", dict(files={"a": one}, git=128), 0, ["git couldn't say"], ["as committed", "UNCOMMITTED"]),
    ("both readers counted", dict(files={"a": one, "b": one}), 0, ["readers: 2 expected, 2 scored (a, b)"], ["refused", "one set only"]),
    ("one reader refused is counted", dict(files={"a": one, "nobody_here": one}), 1, ["readers: 2 expected, 1 scored (a), 1 refused (nobody_here)"], []),
    ("one reader given is counted", dict(files={"a": one}), 0, ["readers: 2 expected, 1 scored (a)"], ["refused"]),
    ("no labels given", dict(files={}), 3, ["usage"], []),
    ("a text is missing", dict(files={"a": one.split("\n", 1)[1]}), 3, ["no label for [1]"], ["word list"]),
    ("a text is there twice", dict(files={"a": one + "3 SUPPORTED\n"}), 3, ["text 3 is there twice"], ["word list"]),
    ("a label that doesn't exist", dict(files={"a": one.replace("20 SUPPORTED", "20 MAYBE")}), 3, ["no label in this line: 20 MAYBE"], ["word list"]),
    ("a quote that isn't in the text", dict(files={"a": lines({4: "words nobody wrote in there"})}), 3, ["the quote for text 4 isn't in the text"], ["word list"]),
    ("a pick that isn't in the text", dict(files={"a": one}, picks={5: "words nobody wrote in there"}), 3, ["my pick isn't in the text: [5]"], ["word list"]),
    ("all quotes miss the list", dict(files={"a": one}), 0, ["in the quoted sentence 0 of 6", "the list found nothing here", "one set only"], ["both marked"]),
    ("all quotes hit the list", dict(files={"a": lines(hits)}), 0, [f"in the quoted sentence {len(hits)} of {len(hits)}", "quoted lower than anywhere: failed"], []),
    ("beats equal chance and not length", dict(files={"a": lines(between)}), 0, ["It beats equal chance and not length"], ["beats both"]),
    ("beats both by less than 2", dict(files={"a": lines({n: hits[n] for n in LISTED[:1]})}), 0, ["less than 2 texts"], ["2 texts or more", "found nothing"]),
    ("marked without a quote", dict(files={"a": lines({**six, 20: None} if 20 not in six else {**six, 1: None})}), 0, ["left out: "], []),
    ("same sentence as my pick", dict(files={"a": one}, picks=six), 0, ["another sentence in 0 of 6", "section 2: no change"], ["propose"]),
    ("another sentence than my pick", dict(files={"a": one}, picks=other), 0, ["another sentence in 6 of 6", "section 2: propose"], ["no change"]),
    ("two of six, exactly a third", dict(files={"a": one}, picks={**six, **{n: other[n] for n in list(six)[:2]}}), 0, ["another sentence in 2 of 6", "section 2: propose"], []),
    ("one of six, under a third", dict(files={"a": one}, picks={**six, **{n: other[n] for n in list(six)[:1]}}), 0, ["another sentence in 1 of 6", "section 2: no change"], []),
    ("five marked decide nothing", dict(files={"a": lines({n: dull[n] for n in first(LISTED + PLAIN, 5)})}), 0, ["fewer than 6", "section 2: decides nothing"], ["propose", "no change"]),
    ("two readers agree", dict(files={"a": one, "b": one}), 0, ["disagreements: 0", "at least 16 of 20: held (20)", "can't say that one reader is harsher"], ["no rule for this", "I blame"]),
    ("six against none is harsher", dict(files={"a": one, "b": lines({})}), 0, ["sign test 6 against 0: p 0.031; a is harsher", "at least 16 of 20: failed (14)"], []),
    ("five against none isn't", dict(files={"a": lines({}), "b": lines({n: dull[n] for n in first(LISTED + PLAIN, 5)})}), 0, ["sign test 0 against 5: p 0.062; I can't say"], []),
    ("clear disagreements have no rule", dict(files={"a": lines(seven), "b": lines({})}), 0, ["disagreements: 7, borderline 0", "no rule for this"], ["I blame"]),
    ("CANT_TELL is borderline", dict(files={"a": lines(seven), "b": lines({n: "=CANT_TELL" for n in seven})}), 0, ["disagreements: 7, borderline 7", "I blame my label definition"], ["no rule for this"]),
    ("SUPPORTED against CANT_TELL is a disagreement", dict(files={"a": lines({}), "b": lines({n: "=CANT_TELL" for n in list(T)[:5]})}), 0, ["disagreements: 5, borderline 5", "sign test 0 against 0"], []),
    ("a listed word in the quote is borderline", dict(files={"a": lines(hits), "b": lines({})}), 0, [f"disagreements: {len(hits)}, borderline {len(hits)}", "I blame"], []),
    ("exactly half borderline", dict(files={"a": one, "b": lines({n: "=CANT_TELL" for n in list(six)[:3]})}), 0, ["disagreements: 6, borderline 3", "I blame"], ["no rule for this"]),
    ("just under half borderline", dict(files={"a": lines(seven), "b": lines({n: "=CANT_TELL" for n in list(seven)[:3]})}), 0, ["disagreements: 7, borderline 3", "no rule for this"], ["I blame"]),
    ("four borderline disagreements decide nothing", dict(files={"a": lines({}), "b": lines({n: "=CANT_TELL" for n in list(T)[:4]})}), 0, ["disagreements: 4, borderline 4"], ["no rule for this", "I blame"]),
    ("four disagreements decide nothing", dict(files={"a": lines({n: dull[n] for n in first(LISTED + PLAIN, 4)}), "b": lines({})}), 0, ["disagreements: 4"], ["no rule for this", "I blame"]),
    ("the key opens the halves", dict(files={"vela": lines({n: dull[n] for n in first(LISTED + PLAIN, 6)})}, key={n: "flagged" if n in six else "never" for n in T}), 0, ["6 in the flagged half, 0 in the never-flagged half. Prediction 1 held"], []),
    ("no key, no halves", dict(files={"vela": one}), 0, [], ["half"]),
]

if __name__ == "__main__":
    print(f"{len(LISTED)} of {len(T)} texts have a listed word and a sentence without one")
    missed = 0
    for name, kw, code, must, mustnt in CASES:
        got, out = run(**kw)
        why = ([f"exit {got}, not {code}"] if got != code else []) + [f"not printed: {m}" for m in must if m not in out] + [f"printed: {m}" for m in mustnt if m in out]
        missed += bool(why)
        print(f"{'MISSED' if why else 'ok    '}  {name}" + (": " + "; ".join(why) + "\n" + out if why else ""))
    print(f"{len(CASES)} cases, {missed} missed")
    sys.exit(1 if missed else 0)

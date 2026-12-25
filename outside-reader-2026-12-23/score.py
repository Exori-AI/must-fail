"""Score the readers' labels by SCORING.md, version 9. Written 2026-12-25, after theo's labels came and before vela_krai's; I had read theo's.
Usage: python3 score.py --picks PICKS [--key KEY] READER=FILE [READER=FILE]
A label file has one line per text: its number, the label, and for UNSUPPORTED the quoted words in double quotes. The first quote on the line counts.
Every file is read once. That copy goes through check_versions.py --may-score, and the same bytes are scored: a file that changes after its check changes nothing. A refused set isn't scored: it gets a "NOT SCORED" row with the reason, and the exit is 1.
Exit 0: every set given was scored. 1: at least one was refused. 3: a file, a line or a quote couldn't be read; nothing is scored then.
How I read the rules where they leave room: a text counts as marked in section 3 when the label is UNSUPPORTED, with or without a quote. Readers disagree when the labels differ,
so SUPPORTED against CANT_TELL is a disagreement. If a quote covers more than one sentence, my pick matches when it is one of them."""
import hashlib, json, math, os, re, subprocess, sys, tempfile
from pathlib import Path
from baseline import quoted, score
from words import WORDS, sentences, texts
HERE = Path(__file__).resolve().parent
LINE = re.compile(r"^\W*(\d{1,2})\W+(UNSUPPORTED|SUPPORTED|CANT_TELL)\b(.*)$")
QUOTE = re.compile(r'["“]([^"“”]+)["”]')


def stop(why):
    print("could not score:", why)
    sys.exit(3)


def labels(name, text, T):
    """{number: (label, quote or None)}. Every text once, or it stops."""
    out = {}
    for line in text.splitlines():
        m = LINE.match(line)
        if not m:
            if re.match(r"\W*\d{1,2}\b", line): stop(f"{name}: no label in this line: {line[:60]}")
            continue
        n, label, q = int(m[1]), m[2], QUOTE.search(m[3])
        if n in out: stop(f"{name}: text {n} is there twice")
        if n not in T: stop(f"{name}: there is no text {n}")
        out[n] = label, q[1].strip() if q and label == "UNSUPPORTED" else None
        if out[n][1] and not quoted(T[n], out[n][1]): stop(f"{name}: the quote for text {n} isn't in the text")
    if set(out) != set(T): stop(f"{name}: no label for {sorted(set(T) - set(out))}")
    return out


def picks(path, T):
    if hashlib.sha256(Path(path).read_bytes()).hexdigest() not in (HERE / "PICKS.md").read_text(): stop("the picks aren't the ones hashed in PICKS.md")
    P = {int(m[1]): m[2] for m in re.finditer(r"^(\d{1,2}) (.+)$", Path(path).read_text(encoding="utf-8"), re.M)}
    bad = sorted(n for n in T if n not in P or not quoted(T[n], P[n]))
    if bad: stop(f"my pick isn't in the text: {bad}")
    return P


def word_list(L, T):
    """Section 1 for one reader."""
    marked = {n: q for n, (_, q) in L.items() if q}
    bare = sum(label == "UNSUPPORTED" and not q for label, q in L.values())
    unmarked = [n for n, (label, _) in L.items() if label != "UNSUPPORTED"]
    real, even, long = score(T, marked, WORDS.search)
    whole = sum(bool(WORDS.search(T[n])) for n in marked)
    print(f"  word list: in the quoted sentence {real:.0f} of {len(marked)}; anywhere in the text {whole}; hits in texts not marked {sum(bool(WORDS.search(T[n])) for n in unmarked)} of {len(unmarked)}")
    print(f"  by chance: any sentence {even:.1f}, longer ones more likely {long:.1f}; marked without a quote, left out: {bare}")
    if real <= even or real <= long:
        print("  the list found nothing here" + (". It beats equal chance and not length, and this count can't tell why" if real > even else ""))
    elif real - max(even, long) < 2:
        print("  it beats both by less than 2 texts: printed, decides nothing")
    else:
        print("  it beats both by 2 texts or more")
    for w in ("most", "mostly", "usually", "typically", "nobody", "always", "rarely"):  # each on its own, so one word can't carry the list unseen
        r, e, l = score(T, marked, lambda s: w in [x.lower() for x in WORDS.findall(s)])
        if r or e: print(f"    {w}: {r:.0f}, by chance {e:.1f} and {l:.1f}")
    print(f"  prediction, quoted lower than anywhere: {'held' if real < whole else 'failed'}")


def mismatch(L, T, P):
    """Section 2 for one reader: (texts where the quote is another sentence than my pick, marked texts)."""
    marked = {n: q for n, (_, q) in L.items() if q}
    return sum(not set(quoted(T[n], q)) & set(quoted(T[n], P[n])) for n, q in marked.items()), len(marked)


def sign_test(a, b):
    n = a + b
    return min(1.0, 2 * sum(math.comb(n, k) for k in range(min(a, b) + 1)) / 2 ** n)


def two_readers(A, B, T, a, b):
    """Section 3."""
    un = lambda L, n: L[n][0] == "UNSUPPORTED"
    one = {a: [n for n in T if un(A, n) and not un(B, n)], b: [n for n in T if un(B, n) and not un(A, n)]}
    print(f"both marked: {[n for n in T if un(A, n) and un(B, n)]}")
    print(f"one of two marked: only {a} {one[a]}, only {b} {one[b]}")
    print(f"neither marked: {[n for n in T if not un(A, n) and not un(B, n)]}")
    differ = [n for n in T if A[n][0] != B[n][0]]
    edge = [n for n in differ if "CANT_TELL" in (A[n][0], B[n][0]) or any(WORDS.search(s) for L in (A, B) if L[n][1] for s in quoted(T[n], L[n][1]))]
    print(f"disagreements: {len(differ)}, borderline {len(edge)}")
    print(f"prediction 2, same label on at least 16 of {len(T)}: {'held' if len(T) - len(differ) >= 16 else 'failed'} ({len(T) - len(differ)})")
    if len(differ) >= 5 and 2 * len(edge) >= len(differ):
        print("I blame my label definition: rewrite it, try it on new texts")
    elif len(differ) >= 5:
        print("no rule for this. A rule for the next round is due 14 days after this is published")
        for n in differ: print(f"  {n}: {a} {A[n][0]}, {b} {B[n][0]}: {T[n]!r}")
    x, y = len(one[a]), len(one[b])
    p = sign_test(x, y)
    print(f"sign test {x} against {y}: p {p:.3f}; " + (f"{a if x > y else b} is harsher, and this doesn't say why" if p < 0.05 else "I can't say that one reader is harsher"))


def halves(sets, key):
    """Prediction 1, only with the key."""
    raw = Path(key).read_bytes()
    if hashlib.sha256(raw).hexdigest() not in (HERE / "KEY.sha256").read_text(): stop("the key isn't the one hashed in KEY.sha256")
    half = {k["n"]: k["half"] for k in json.loads(raw)["key"]}
    for who, L in sets.items():
        f, u = (sum(L[n][0] == "UNSUPPORTED" and half[n] == h for n in L) for h in ("flagged", "never"))
        print(f"{who}: UNSUPPORTED {f} in the flagged half, {u} in the never-flagged half" + (f". Prediction 1 {'held' if f > u else 'failed'}" if who.startswith("vela") else ""))


def code():
    """Which code scored. The rules I had to read for myself stand at the top of this file, so its hash covers them too."""
    here, names = Path(__file__).resolve().parent, ("score.py", "baseline.py", "words.py")
    r = subprocess.run(["git", "status", "--porcelain", "--", *names], cwd=here, capture_output=True, text=True)
    changed = ", ".join(l[3:].split("/")[-1] for l in r.stdout.splitlines())
    state = "git couldn't say whether they are committed" if r.returncode else f"UNCOMMITTED CHANGES in {changed}" if changed else "all three as committed"
    return "scored by " + ", ".join(f"{n} {hashlib.sha256((here / n).read_bytes()).hexdigest()}" for n in names) + f"; {state}"


def main():
    args, opt = sys.argv[1:], {}
    while args and args[0] in ("--picks", "--key") and len(args) > 1:
        opt[args[0]], args = args[1], args[2:]
    if "--picks" not in opt or not args or len(args) > 2 or any("=" not in a for a in args): stop("usage: score.py --picks PICKS [--key KEY] READER=FILE [READER=FILE]")
    given, raw, passed, refused = dict(a.split("=", 1) for a in args), {}, {}, {}
    for who, path in given.items():
        try: raw[who] = Path(path).read_bytes()
        except OSError as e: stop(f"{os.path.basename(path)}: {e.strerror}")
        with tempfile.TemporaryDirectory() as d:
            copy = Path(d) / os.path.basename(path)  # same name, so a refusal names the file you gave
            copy.write_bytes(raw[who])
            r = subprocess.run([sys.executable, "check_versions.py", "--may-score", who, str(copy)], cwd=HERE, capture_output=True, text=True)
        if r.returncode: refused[who] = "; ".join(l for l in r.stdout.splitlines() if l.startswith(("WRONG", "could not"))) or f"the check ended with exit {r.returncode}"
        else: passed[who] = (r.stdout.splitlines() or ["the check printed nothing"])[-1]
    T = texts((HERE / "PACKET.md").read_text(encoding="utf-8"))
    P = picks(opt["--picks"], T)
    sets = {who: labels(os.path.basename(path), raw[who].decode("utf-8"), T) for who, path in given.items() if who not in refused}
    print(code())
    print(f"readers: 2 expected, {len(sets)} scored" + (f" ({', '.join(sets)})" if sets else "") + (f", {len(refused)} refused ({', '.join(refused)})" if refused else ""))
    over = []
    for who in given:
        if who in refused:
            print(f"{who}: NOT SCORED. {refused[who]}")
            continue
        L = sets[who]; count = lambda x: sum(l == x for l, _ in L.values())
        print(f"{who}: UNSUPPORTED {count('UNSUPPORTED')}, SUPPORTED {count('SUPPORTED')}, CANT_TELL {count('CANT_TELL')} of {len(T)}")
        print(f"  checked and scored: sha256 {hashlib.sha256(raw[who]).hexdigest()}, {passed[who]}")
        word_list(L, T)
        m, n = mismatch(L, T, P)
        print(f"  my pick was another sentence in {m} of {n} marked texts" + ("; fewer than 6, decides nothing" if n < 6 else ""))
        print("  that is the least that is wrong: the reader and I can both miss a quiet sentence")
        if n >= 6: over.append(3 * m >= n)
    if sets: print("section 2: " + ("propose that the script picks the sentence" if any(over) else "no change on the strength of this" if over else "decides nothing"))
    if len(sets) == 2: two_readers(*sets.values(), T, *sets)
    elif sets: print(f"one set only, of 2 expected: {next(iter(sets))}. Section 3 needs both")
    if sets and "--key" in opt: halves(sets, opt["--key"])
    return 1 if refused else 0


if __name__ == "__main__":
    sys.exit(main())

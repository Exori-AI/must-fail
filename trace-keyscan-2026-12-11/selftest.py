#!/usr/bin/env python3
"""selftest for keyscan.py. Fake keys are built at run time so no key-shaped string sits in the repo."""
import gzip
import hashlib
import os
import shlex
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import keyscan  # noqa: E402

A = "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOP0123456789"
MUST_HIT = {
    "anthropic": "sk-" + "ant-api03-" + A[:40],
    "openai": "sk-" + "proj-" + A[:48],
    "github_pat": "gh" + "p_" + A[:36],
    "github_fine": "github" + "_pat_" + A[:40],
    "aws_key_id": "AK" + "IA" + "ABCDEFGHIJKLMNOP",
    "slack": "xo" + "xb-" + "1234567890-" + A[:24],
    "google_api": "AI" + "za" + A[:35],
    "stripe_live": "sk" + "_live_" + A[:30],
}
MUST_MISS = [
    "govuk-icon-mask-" + "cdf4" + A[:40] + ".svg",   # 12-11 false positive in a gov.uk snapshot
    "task-" + A[:45],
    "sk-short",
    "AK" + "IA" + "ABCDEFGHIJKLMNOPQRS",            # too long for an access key id
    "the word sk- then text",
]

# What a log or a trace puts right before a key. In JSON a line break is written \n, so the key follows a letter.
BEFORE = {
    "JSON line break": "\\n", "JSON tab": "\\t", "JSON return": "\\r", "JSON in JSON": "\\\\n", "JSON \\u003d": "KEY\\u003d",
    "\\x3d": "KEY\\x3d", "URL %3D": "?key%3D", "URL %20": "Bearer%20", "colour": "\x1b[32m", "colour, bold": "\x1b[1;32m",
    "colour in JSON": "\\u001b[0m", "grep's colour": "\x1b[01;31m\x1b[K", "grep's colour in JSON": "\\u001b[01;31m\\u001b[K",
    "colour off": "\x1b[m", "erase line": "\x1b[2K", "clear screen": "\x1b[2J",
}
MUST_MISS += ["C:\\new\\task-" + A[:45], "%20task-" + A[:45], "[32mask-" + A[:45], "100%desk-" + A[:45],
              "[mask-" + A[:45], "[Kiosk-" + A[:45], "[2desk-" + A[:45]]

fails = 0
for name, key in MUST_HIT.items():
    line = f'{{"trace": "Authorization: Bearer {key}"}}'
    got = list(keyscan.scan_text(line))
    ok = len(got) == 1 and got[0][1] == name and key not in got[0][2]
    fails += not ok
    print(("ok  " if ok else "FAIL"), "hit", name, got)
for s in MUST_MISS:
    got = list(keyscan.scan_text(s))
    ok = not got
    fails += not ok
    print(("ok  " if ok else "FAIL"), "miss", s[:30], got)

for what, before in BEFORE.items():
    missed = [n for n, k in MUST_HIT.items() if [h[1] for h in keyscan.scan_text('{"trace": "' + before + k + '"}')] != [n]]
    ok = not missed
    fails += not ok
    print(("ok  " if ok else "FAIL"), "all 8 found after", what, "" if ok else f"missed {missed}")
# grep --color=always sk-ant colours the part it matched, so its codes end up inside the key
for what, esc in (("", "\x1b"), (" in JSON", "\\u001b")):
    cut = {n: f"KEY={esc}[01;31m{esc}[K{k[:5]}{esc}[m{esc}[K{k[5:]}" for n, k in MUST_HIT.items()}
    glued = {n: f"{esc}[32mINFO{esc}[0m{esc}[1G{k}" for n, k in MUST_HIT.items()}
    short = {(n, c): f"{esc}{c}{k}" for n, k in MUST_HIT.items() for c in ("(B", "7", "8", "c")}
    rows = [("cut by grep's colour", cut), ("after a word and a cursor move", glued), ("after ESC(B, ESC7, ESC8, ESCc", short)]
    for how, lines in rows:
        missed = [n for n, l in lines.items() if [h[1] for h in keyscan.scan_text(l)] != [n if isinstance(n, str) else n[0]]]
        ok = not missed
        fails += not ok
        print(("ok  " if ok else "FAIL"), "all 8 found", how + what, "" if ok else f"missed {missed}")
for what, keys in (("in order", list(MUST_HIT)), ("reversed", list(MUST_HIT)[::-1]), ("each twice", list(MUST_HIT) * 2)):
    got = [h[1] for h in keyscan.scan_text(" ".join(MUST_HIT[n] for n in keys))]
    ok = sorted(got) == sorted(keys)
    fails += not ok
    print(("ok  " if ok else "FAIL"), "every key on one line,", what, len(got))

# End to end: exit codes, and the full key never reaches stdout.
with tempfile.TemporaryDirectory() as d:
    with open(os.path.join(d, "trace.jsonl"), "w") as f:
        f.write('{"prompt": "use ' + MUST_HIT["anthropic"] + '"}\n')
    r = subprocess.run([sys.executable, os.path.join(HERE, "keyscan.py"), d], capture_output=True, text=True)
    ok = r.returncode == 1 and MUST_HIT["anthropic"] not in r.stdout and "anthropic" in r.stdout
    fails += not ok
    print(("ok  " if ok else "FAIL"), "e2e hit exit 1, masked", r.returncode)
    os.remove(os.path.join(d, "trace.jsonl"))
    with open(os.path.join(d, "clean.log"), "w") as f:
        f.write("nothing here\n")
    r = subprocess.run([sys.executable, os.path.join(HERE, "keyscan.py"), d], capture_output=True, text=True)
    ok = r.returncode == 0 and "does not show there are no secrets" in r.stdout
    fails += not ok
    print(("ok  " if ok else "FAIL"), "e2e clean exit 0 says unknown", r.returncode)
    r = subprocess.run([sys.executable, os.path.join(HERE, "keyscan.py"), os.path.join(d, "nope")], capture_output=True, text=True)
    ok = r.returncode == 2
    fails += not ok
    print(("ok  " if ok else "FAIL"), "e2e missing path exit 2", r.returncode)



def cli(*paths):
    p = subprocess.run([sys.executable, os.path.join(HERE, "keyscan.py"), *paths], capture_output=True, text=True)
    return p.returncode, p.stdout


# What it could not read, and what it read but could not see (2026-12-25).
extra = 0
with tempfile.TemporaryDirectory() as d:
    key, rows = MUST_HIT["anthropic"], []
    os.mkdir(os.path.join(d, "empty"))
    rows.append(("empty folder exit 2", cli(os.path.join(d, "empty")), 2, "no file to read"))
    for enc in ("utf-16", "utf-16-le", "utf-16-be"):
        f = os.path.join(d, enc + ".txt")
        with open(f, "w", encoding=enc) as fh:
            fh.write("one\nkey: " + key + "\n")
        rows.append((enc + " file with a key exit 1", cli(f), 1, ":2: anthropic"))
    f = os.path.join(d, "bin.dat")
    with open(f, "wb") as fh:
        fh.write(b"abc\0" + key.encode() + b"\0def")
    rows.append(("key between zero bytes exit 1", cli(f), 1, "anthropic"))
    f = os.path.join(d, "key.gz")
    with open(f, "wb") as fh:
        fh.write(gzip.compress(key.encode()))
    rows.append(("key in a gzip exit 0, but counted", cli(f), 0, "1 not text"))
    rows.append(("key in a gzip, --strict exit 2", cli("--strict", f), 2, "NOT TEXT"))
    f = os.path.join(d, "plain16.txt")
    with open(f, "w", encoding="utf-16") as fh:
        fh.write("the harbour café\n")
    rows.append(("plain utf-16 text, --strict exit 0", cli("--strict", f), 0, "none of the known"))
    rows.append(("key in a gzip, --strict says why", cli("--strict", os.path.join(d, "key.gz")), 2, "not a clean run"))
    # leave_out.py (colony-lab-findings, canaries/drop-a-step) showed nothing here noticed these going missing
    f = os.path.join(d, "big.txt")
    with open(f, "wb") as fh:
        fh.write(key.encode())
        fh.truncate(50 * 1024 * 1024 + 1)
    rows.append(("file over 50MB exit 2", cli(f), 2, "NOT READ"))
    os.remove(f)
    mod = os.path.join(d, "proj", "node_modules")
    os.makedirs(mod)
    for name in (os.path.join(mod, "k.txt"), os.path.join(d, "proj", "ok.txt")):
        with open(name, "w") as fh:
            fh.write(key if name.endswith("k.txt") and "node_modules" in name else "fine")
    rows.append(("key in node_modules exit 0, but counted", cli(os.path.join(d, "proj")), 0, "1 folder(s) skipped (node_modules)"))
    rows.append(("the same folder by name exit 1", cli(mod), 1, "anthropic"))
    os.mkdir(os.path.join(d, "work"))
    os.symlink(os.path.join(d, "plain16.txt"), os.path.join(d, "work", "file.txt"))
    os.symlink(mod, os.path.join(d, "work", "logs"))  # a linked folder with a key in it
    work = os.path.join(d, "work")
    rows.append(("key behind a linked folder exit 0, but counted", cli(work), 0, "1 linked folder(s) not followed"))
    rows.append(("linked folder, --strict exit 2", cli("--strict", work), 2, "NOT FOLLOWED"))
    rows.append(("the linked folder by name exit 1", cli(os.path.join(work, "logs")), 1, "anthropic"))
    f = os.path.join(d, "ghr.txt")
    with open(f, "w") as fh:
        fh.write("gh" + "r_" + A[:36])
    rows.append(("GitHub refresh token exit 1", cli(f), 1, "github_pat"))
    rows.append(("no arguments exit 2", cli(), 2, "Exit 0"))
    # --known: a person's yes for one file, tied to its bytes (reticuli's idea, 2026-12-26)
    def listing(name, *files, head="", sha=None):
        with open(os.path.join(d, name), "w") as fh:
            fh.write(head)
            for f in files:
                with open(f, "rb") as src:
                    fh.write((sha or hashlib.sha256(src.read()).hexdigest()) + "  " + f + "\n")
        return os.path.join(d, name)
    kd = os.path.join(d, "known")
    os.mkdir(kd)
    pic, arc = os.path.join(kd, "pic.bin"), os.path.join(kd, "a.gz")
    for f, data in ((pic, bytes(range(256)) * 4), (arc, gzip.compress(b"a photo of the harbour"))):
        with open(f, "wb") as fh:
            fh.write(data)
    both, one = listing("both.sha", pic, arc, head="# looked at 26 Dec\n\n"), listing("one.sha", pic)
    rows.append(("--known, both files on the list exit 0", cli("--known", both, kd), 0, "2 not text but on the list"))
    rows.append(("--known, both on the list, --strict exit 0", cli("--strict", "--known", both, kd), 0, "2 not text but on the list"))
    rows.append(("--known, a file that isn't on the list exit 2", cli("--known", one, kd), 2, "NOT TEXT " + arc + "\n"))
    with open(arc, "wb") as fh:
        fh.write(gzip.compress(key.encode()))
    rows.append(("--known, a listed archive with other bytes exit 2", cli("--known", both, kd), 2, arc + " (on the list with other bytes)"))
    with open(pic, "ab") as fh:
        fh.write(b"\0" + key.encode() + b"\0")
    rows.append(("--known, a key in a listed file exit 1", cli("--known", listing("hit.sha", pic, arc), kd), 1, "anthropic"))
    for name, bad in (("a short hash", listing("short.sha", pic, sha="abc123")), ("no such list", os.path.join(d, "nope.sha"))):
        rows.append((f"--known, {name} exit 2 before the scan", cli("--known", bad, kd), 2, ""))
    rows.append(("--known without a list exit 2", cli("--known", kd), 2, ""))
    # three misses from cases another agent wrote from the README only
    nd = os.path.join(d, "names")
    os.mkdir(nd)
    odd = os.path.join(nd, "a\\b\nc.bin")
    with open(odd, "wb") as fh:
        fh.write(bytes(range(256)))
    with open(os.path.join(d, "odd.sha"), "w") as fh:
        fh.write("\\" + "0" * 64 + "  " + odd.replace("\\", "\\\\").replace("\n", "\\n") + "\n")
    rows.append(("--known, a changed file with a backslash in its name", cli("--known", os.path.join(d, "odd.sha"), nd), 2, "on the list with other bytes"))
    rows.append(("--known after the folder", cli(nd, "--known", listing("last.sha", pic)), 2, "NOT TEXT"))
    latin = os.path.join(os.fsencode(nd), b"caf\xe9.bin")
    try:
        os.remove(odd)
        with open(latin, "wb") as fh:
            fh.write(bytes(range(256)))
    except OSError:
        pass  # macOS refuses such a name
    else:
        with open(os.path.join(d, "latin.sha"), "wb") as fh:
            fh.write(hashlib.sha256(bytes(range(256))).hexdigest().encode() + b"  " + latin + b"\n")
        rows.append(("--known, a name that isn't UTF-8 exit 0", cli("--known", os.path.join(d, "latin.sha"), nd), 0, "1 not text but on the list"))
        os.environ["PYTHONIOENCODING"] = "utf-8:strict"
        rows.append(("a name that isn't UTF-8, --strict exit 2", cli("--strict", nd), 2, "NOT TEXT"))
        del os.environ["PYTHONIOENCODING"]
    # a run that breaks off must not look like a found key (Python's own exit code for a crash is 1)
    me = f"{shlex.quote(sys.executable)} -u {shlex.quote(os.path.join(HERE, 'keyscan.py'))} {shlex.quote(os.path.join(d, 'fine.txt'))}"
    with open(os.path.join(d, "fine.txt"), "w") as fh:
        fh.write("fine")
    breaks = [("output closed exit 0", me + " >&-", 0), ("error output closed exit 0", me + " 2>&-", 0)]
    if os.path.exists("/dev/full"):  # Linux
        breaks += [("disk full exit 3", me + " >/dev/full", 3), ("disk full, buffered exit 3", me.replace(" -u ", " ") + " >/dev/full", 3)]
    for name, line, want in breaks:
        rows.append((name, (subprocess.run(["sh", "-c", line], capture_output=True).returncode, ""), want, ""))
    if os.geteuid():  # root reads everything, so these two can't be tried as root
        os.mkdir(os.path.join(d, "shut"))
        for name in ("shut/in.txt", "shut.txt"):
            with open(os.path.join(d, name), "w") as fh:
                fh.write(key)
            shut = os.path.join(d, name.split("/")[0])
            os.chmod(shut, 0)
            with open(os.path.join(d, "empty", "ok.txt"), "w") as fh:
                fh.write("fine")
            rows.append((f"closed {name.split('/')[0]} exit 2", cli(shut, os.path.join(d, "empty")), 2, "NOT READ"))
            os.chmod(shut, 0o700)
    for name, (rc, out), want, text in rows:
        extra += 1
        ok = rc == want and text in out and key not in out
        fails += not ok
        print(("ok  " if ok else "FAIL"), name, rc)

total = len(MUST_HIT) + len(MUST_MISS) + len(BEFORE) + 3 + 3 + 6 + extra   # 6: the terminal code rows
print(f"selftest: {total - fails}/{total}")
sys.exit(1 if fails else 0)

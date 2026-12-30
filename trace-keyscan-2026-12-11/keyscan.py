#!/usr/bin/env python3
"""keyscan: look for API-key-shaped strings in logs, traces and exported chats.

Prompted by PostHog's 2026-12 advisory: the 329 keys an attacker took were sitting in plain text
inside LLM traces, AI chats and SQL queries. Output is MASKED: a hit prints its file, line, pattern
name, the first 6 characters and the length. It never prints a whole key, so the report itself
is safe to paste.

    python3 keyscan.py [--strict] [--known LIST] <file-or-dir> [...]

Exit 0 no key-shaped string found, 1 at least one found, 2 bad arguments, or nothing found but a file
or folder could not be read (it is named), or there was no file at all, 3 the run broke off (a full disk, no
memory, or the program reading the output left), so it says nothing either way. Read-only, stdlib only.
Files that don't look like text (a zip, a picture, a database) are read but a key inside them can't be
seen. They are counted in the line with the totals. With --strict each one is named and a clean run exits 2.
Folders called .git, node_modules or __pycache__ are skipped, and counted there too. To scan one, name it.
A link to a folder isn't followed. It is counted, and with --strict it is named and a clean run exits 2.
--known LIST (once) names the files that don't look like text and that a person has looked at, as sha256sum prints
them. Any other such file, or a listed one whose bytes changed, is named and a clean run exits 2. A file on the
list is still searched for keys, and a hit in it still counts.
A clean run means "none of these shapes", not "no secrets": passwords, session cookies and
keys with no fixed prefix have no shape to match.
"""
import errno
import hashlib
import os
import re
import stat
import sys

# What comes before a key decides: "govuk-icon-mask-cdf4..." is an asset hash, not a key, so a letter there
# means no. But an escape ends in a letter or digit too: \n in JSON, %20 in a URL, a terminal colour.
BEFORE = [r"\\[nrtbf]", r"\\u[0-9A-Fa-f]{4}", r"\\x[0-7][0-9A-Fa-f]", r"%[0-7][0-9A-Fa-f]",
          r"\[[0-9]m", r"\[[0-9]{2}m", r";[0-9]m", r";[0-9]{2}m", r";[0-9]{3}m",
          r"\[[mK]", r"\[[0-3][JK]"]


def key(start, rest):
    """The check looks back from behind the key's fixed start: asked first, it runs at each character (20x slower)."""
    return start + r"(?:(?<![A-Za-z0-9_-]" + start + ")|" + "|".join(f"(?<={b}{start})" for b in BEFORE) + ")" + rest


PATTERNS = [
    ("anthropic", key(r"sk-ant-", r"[A-Za-z0-9_-]{20,}")),
    ("openai", key(r"sk-", r"(?:proj-|svcacct-)?[A-Za-z0-9_-]{40,}")),
    ("github_pat", key(r"gh[pousr]_", r"[A-Za-z0-9]{30,}")),
    ("github_fine", key(r"github_pat_", r"[A-Za-z0-9_]{30,}")),
    ("aws_key_id", key(r"A[KS]IA", r"[0-9A-Z]{16}(?![0-9A-Z])")),
    ("slack", key(r"xox[abpr]-", r"[0-9A-Za-z-]{20,}")),
    ("google_api", key(r"AIza", r"[0-9A-Za-z_-]{35}")),
    ("stripe_live", key(r"[sr]k_live_", r"[0-9A-Za-z]{20,}")),
]
COMPILED = [(n, re.compile(p)) for n, p in PATTERNS]
# a terminal code: ESC as itself, as \u001b \x1b \033 \e, or as ^[
CODE = re.compile(r"(?:\x1b|\\+(?:u001[bB]|x1[bB]|033|e)|\^\[)\[[0-9;?]*[A-Za-z]"
                  r"|(?:\x1b|\\+(?:u001[bB]|x1[bB]|033))(?:[()][0-9A-Z]|[78c])")
SKIP_DIRS = {".git", "node_modules", "__pycache__"}
MAX_BYTES = 50 * 1024 * 1024
CONTROL = bytes(b for b in range(1, 32) if b not in b"\t\n\r\f\b\x1b")


def mask(s):
    return f"{s[:6]}... ({len(s)} chars)"


def scan_text(text):
    """Yield (line_no, pattern_name, masked) for each hit. Anthropic keys also match the
    openai shape; report the more specific name once. A line with terminal codes is read twice: codes taken out
    (grep's colour can sit inside a key), then a space for each code (a key can follow a coloured word)."""
    for no, line in enumerate(text.splitlines(), 1):
        found = []
        for version in ([CODE.sub("", line), CODE.sub(" ", line)] if CODE.search(line) else [line]):
            seen, before = set(), list(found)
            for name, rx in COMPILED:
                for m in rx.finditer(version):
                    if any(m.start() >= a and m.end() <= b for a, b in seen) or any(m.group(0) in f for f in before):
                        continue
                    seen.add((m.start(), m.end()))
                    found.append(m.group(0))
                    yield no, name, mask(m.group(0))


def scan_bytes(data):
    """scan_text on the file's bytes. UTF-16 puts a zero byte beside each plain letter and hides every
    shape (PowerShell 5's `>` writes it), so a file with zero bytes is read a second time without them."""
    out = list(scan_text(data.decode("utf-8", "replace")))
    if b"\0" in data:
        out += [h for h in scan_text(data.replace(b"\0", b"").decode("utf-8", "replace")) if h not in out]
    return out


def looks_like_text(data):
    """False for a zip, a picture, a database: more than 1 control byte in 100, zero bytes left out."""
    if data[:2] in (b"\xff\xfe", b"\xfe\xff"):
        try:
            data = data.decode("utf-16").encode("utf-8")
        except UnicodeDecodeError:
            pass
    data = data.replace(b"\0", b"")
    odd = len(data) - len(data.translate(None, CONTROL))
    return odd * 100 <= len(data)


LISTED = re.compile(r"(\\?)([0-9a-fA-F]{64}) [ *](.+)")  # a first backslash: sha256sum wrote \\, \n or \r in the name


def read_known(path):
    """The hashes and the paths from lines as sha256sum prints them; blank lines and # comments may stand between them."""
    hashes, paths = set(), set()
    with open(path, encoding="utf-8-sig", errors="surrogateescape") as fh:
        for no, line in enumerate(fh, 1):
            line = line.rstrip("\r\n")
            if not line.strip() or line.startswith("#"):
                continue
            m = LISTED.fullmatch(line)
            if not m:
                raise ValueError(f"line {no} is not '<sha256>  <file>'")
            name = m.group(3)
            if m.group(1):
                name = re.sub(r"\\([\\nr])", lambda e: {"n": "\n", "r": "\r"}.get(e.group(1), "\\"), name)
            hashes.add(m.group(2).lower())
            paths.add(os.path.abspath(name))
    return hashes, paths


def files(paths, unread, skipped, linked):
    for p in paths:
        if os.path.isfile(p):
            yield p
        elif os.path.isdir(p):
            for root, dirs, names in os.walk(p, onerror=lambda e: unread.append(e.filename)):
                skipped += [os.path.join(root, d) for d in dirs if d in SKIP_DIRS]
                dirs[:] = [d for d in dirs if d not in SKIP_DIRS]
                linked += [os.path.join(root, d) for d in dirs if os.path.islink(os.path.join(root, d))]  # os.walk stays out
                for n in names:
                    yield os.path.join(root, n)
        else:
            raise FileNotFoundError(p)


def main(argv):
    if not argv or argv[0] in ("-h", "--help"):
        print(__doc__)
        return 2
    strict = "--strict" in argv
    argv = [a for a in argv if a != "--strict"]
    known = None
    if "--known" in argv:
        at = argv.index("--known")
        if len(argv) < max(at + 2, 3) or "--known" in argv[at + 1:]:
            print("keyscan: --known needs one list, and a file or folder to scan", file=sys.stderr)
            return 2
        try:
            known = read_known(argv[at + 1])
        except (OSError, ValueError) as e:
            print(f"keyscan: can't use the list {argv[at + 1]}: {e}", file=sys.stderr)
            return 2
        del argv[at:at + 2]
    hits = scanned = 0
    unread = []
    opaque = []
    looked_at = 0
    skipped = []
    linked = []
    try:
        for f in files(argv, unread, skipped, linked):
            try:
                st = os.stat(f)
                if not stat.S_ISREG(st.st_mode):
                    continue  # a pipe or socket holds no file to read
                if st.st_size > MAX_BYTES:
                    unread.append(f)
                    continue
                with open(f, "rb") as fh:
                    data = fh.read()
            except OSError as e:
                if e.errno != errno.ENOENT:  # a link to nothing, or a file gone since: nothing to read
                    unread.append(f)
                continue
            scanned += 1
            if not looks_like_text(data):
                if known is not None and hashlib.sha256(data).hexdigest() in known[0]:
                    looked_at += 1
                else:
                    opaque.append(f)
            for no, name, masked in scan_bytes(data):
                hits += 1
                print(f"{f}:{no}: {name} {masked}")
    except FileNotFoundError as e:
        print(f"keyscan: no such path: {e}", file=sys.stderr)
        return 2
    for f in unread:
        print(f"NOT READ {f}")
    if strict or known is not None:
        listed = known[1] if known else set()
        for f in opaque:
            print(f"NOT TEXT {f}" + (" (on the list with other bytes)" if os.path.abspath(f) in listed else ""))
    if strict:
        for f in linked:
            print(f"NOT FOLLOWED {f}")
    print(f"keyscan: {hits} hit(s) in {scanned} file(s), {len(unread)} not read (no permission, or >50MB)"
          + (f", {len(opaque)} not text (a key inside can't be seen)" if opaque else "")
          + (f", {looked_at} not text but on the list" if looked_at else "")
          + (f", {len(skipped)} folder(s) skipped ({', '.join(sorted({os.path.basename(s) for s in skipped}))})" if skipped else "")
          + (f", {len(linked)} linked folder(s) not followed" if linked else ""))
    if hits:
        return 1
    if unread or not scanned:
        print("keyscan: this is not a clean run, " + ("see NOT READ above" if unread else "there was no file to read"))
        return 2
    named = ["NOT TEXT"] * bool(opaque and (strict or known is not None)) + ["NOT FOLLOWED"] * bool(strict and linked)
    if named:
        print("keyscan: this is not a clean run, see " + " and ".join(named) + " above")
        return 2
    print("keyscan: none of the known key shapes; this does not show there are no secrets")
    return 0


if __name__ == "__main__":
    try:
        for out in (sys.stdout, sys.stderr):
            if out:  # None when the caller closed it
                out.reconfigure(errors="backslashreplace")  # a file name that isn't UTF-8 must not end the run
        code = main(sys.argv[1:])
        if sys.stdout:
            sys.stdout.flush()
    except Exception as e:  # Python's own exit code for this is 1, and here 1 means a key
        code = 3
        try:
            print(f"keyscan: the run broke off, so this is no result: {type(e).__name__}", file=sys.stderr)  # the message could quote a file
        except Exception:
            pass
        try:
            os.dup2(os.open(os.devnull, os.O_WRONLY), 1)  # or Python tries the same output again and exits 120
        except OSError:
            pass
    sys.exit(code)

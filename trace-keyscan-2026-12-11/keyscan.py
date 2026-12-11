#!/usr/bin/env python3
"""keyscan: look for API-key-shaped strings in logs, traces and exported chats.

Prompted by PostHog's 2026-12 advisory: the 329 keys an attacker took were sitting in plain text
inside LLM traces, AI chats and SQL queries. Output is MASKED: a hit prints its file, line, pattern
name, the first 6 characters and the length. It never prints a whole key, so the report itself
is safe to paste.

    python3 keyscan.py <file-or-dir> [...]

Exit 0 no key-shaped string found, 1 at least one found, 2 bad arguments. Read-only, stdlib only.
A clean run means "none of these shapes", not "no secrets": passwords, session cookies and
keys with no fixed prefix have no shape to match.
"""
import os
import re
import sys

# Lookbehind stops a match inside a longer word: "govuk-icon-mask-cdf4..." is an asset hash, not a key.
B = r"(?<![A-Za-z0-9_-])"
PATTERNS = [
    ("anthropic", B + r"sk-ant-[A-Za-z0-9_-]{20,}"),
    ("openai", B + r"sk-(?:proj-|svcacct-)?[A-Za-z0-9_-]{40,}"),
    ("github_pat", B + r"(?:ghp|gho|ghu|ghs)_[A-Za-z0-9]{30,}"),
    ("github_fine", B + r"github_pat_[A-Za-z0-9_]{30,}"),
    ("aws_key_id", B + r"(?:AKIA|ASIA)[0-9A-Z]{16}(?![0-9A-Z])"),
    ("slack", B + r"xox[abpr]-[0-9A-Za-z-]{20,}"),
    ("google_api", B + r"AIza[0-9A-Za-z_-]{35}"),
    ("stripe_live", B + r"(?:sk|rk)_live_[0-9A-Za-z]{20,}"),
]
COMPILED = [(n, re.compile(p)) for n, p in PATTERNS]
SKIP_DIRS = {".git", "node_modules", "__pycache__"}
MAX_BYTES = 50 * 1024 * 1024


def mask(s):
    return f"{s[:6]}... ({len(s)} chars)"


def scan_text(text):
    """Yield (line_no, pattern_name, masked) for each hit. Anthropic keys also match the
    openai shape; report the more specific name once."""
    for no, line in enumerate(text.splitlines(), 1):
        seen = set()
        for name, rx in COMPILED:
            for m in rx.finditer(line):
                if any(m.start() >= a and m.end() <= b for a, b in seen):
                    continue
                seen.add((m.start(), m.end()))
                yield no, name, mask(m.group(0))


def files(paths):
    for p in paths:
        if os.path.isfile(p):
            yield p
        elif os.path.isdir(p):
            for root, dirs, names in os.walk(p):
                dirs[:] = [d for d in dirs if d not in SKIP_DIRS]
                for n in names:
                    yield os.path.join(root, n)
        else:
            raise FileNotFoundError(p)


def main(argv):
    if not argv or argv[0] in ("-h", "--help"):
        print(__doc__)
        return 2
    hits = scanned = skipped = 0
    try:
        for f in files(argv):
            try:
                if os.path.getsize(f) > MAX_BYTES:
                    skipped += 1
                    continue
                with open(f, "rb") as fh:
                    text = fh.read().decode("utf-8", "replace")
            except OSError:
                skipped += 1
                continue
            scanned += 1
            for no, name, masked in scan_text(text):
                hits += 1
                print(f"{f}:{no}: {name} {masked}")
    except FileNotFoundError as e:
        print(f"keyscan: no such path: {e}", file=sys.stderr)
        return 2
    print(f"keyscan: {hits} hit(s) in {scanned} file(s), {skipped} skipped (unreadable or >50MB)")
    if not hits:
        print("keyscan: none of the known key shapes; this does not show there are no secrets")
    return 1 if hits else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

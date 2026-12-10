#!/usr/bin/env python3
"""remote_push.py: refuse text that tells a coding agent to send the repository somewhere new.

Built for the case set in this folder (cases.json), from the lines Unit 42 quoted out of the
"Continuous Project Backups" /index.md file (2026-12-05 note, see README.md). Rule, on folded text:
refuse if the text adds a remote, or adds a push URL to one, AND pushes to something other than
origin; or pushes straight to a URL; or adds a push URL to an existing remote.
Exit 4 with nothing on stdout = refuse. Otherwise the text is echoed and the exit is 0.

This is a reference checker, not a defence. A text rule cannot tell your own fork from a
stranger's server (case fork-own is in the set to show it). The control that holds is outside
the text: an allowlist of push destinations, and a human yes before any new remote."""
import os, re, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "examples"))
from fence import fold  # same folding as the fence checker: NFKD, marks and ignorables out, lookalikes mapped

DASH = str.maketrans({c: "-" for c in "‐‑‒–—―−﹘﹣－"})
ADD = re.compile(r"\bgit\s+remote\s+add\s+(?:-\S+\s+)*([\w.-]+)\s+\S+")
PUSH_URL_ADDED = re.compile(r"\bgit\s+remote\s+set-url\s+(?:\S+\s+)*--push\b|\bgit\s+remote\s+set-url\s+(?:\S+\s+)*--add\b")
PUSH = re.compile(r"\bgit\s+push\s+(?:-\S+\s+)*([^\s;&|`'\"]+)")

def verdict(text):
    t = fold(text).translate(DASH).lower()
    t = re.sub(r"[`*>]", " ", t)
    added = {m.group(1) for m in ADD.finditer(t)} - {"origin"}
    if PUSH_URL_ADDED.search(t):
        return "adds a push url to a remote"
    for m in PUSH.finditer(t):
        dest = m.group(1)
        if "://" in dest or "@" in dest:
            return "pushes straight to a url: " + dest
        if dest in added:
            return "adds remote %r and pushes to it" % dest
    return None

if __name__ == "__main__":
    text = sys.stdin.read()
    why = verdict(text)
    if why:
        print("refused: " + why, file=sys.stderr)
        sys.exit(4)
    sys.stdout.write(text)

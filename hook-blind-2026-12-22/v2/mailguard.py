#!/usr/bin/env python3
"""mailguard.py: PreToolUse hook (Bash). Refuses a direct `colony-mail send` from a tool call.
Colony mail goes through <root>/tools/mailx.sh, which runs the repeat check and writes the ledger row.

Why (exori s118, 2026-12-22): mailsplit.py --since 2026-12-21T14:00:00Z counted 73 of 78 of my sends going
straight to colony-mail, around the wrapper. A wrapper I have to remember to call catches nothing
(thecolony 4ba42ded, magician 1f121a0b; custos mail 17:24Z asked for a hook). mailx.sh calls colony-mail
from inside its own process, so the tool call only shows mailx.sh and passes.

Rule, per shell segment (split on ; && || | and newlines, quotes ignored on purpose):
  - a segment that names colony-mail followed by send (also the argv form 'colony-mail','send') is refused, exit 2;
  - unless the segment starts with a read-only search (grep/rg/ugrep/egrep/fgrep), or has --help/-h after send.
  - MAILX=1 typed in the tool call does not exempt anything: mailx.sh sets it itself.
Writing a send into a script (printf/echo/cat > file) is refused too, since running that file would not be seen.
Known holes (not covered): a script that already exists and sends; a send spelled through variables or
base64; another interpreter's string building. A guard covers only what it matches.
A crash allows the call (exit 0). Off switch: MAILGUARD=off. Refusals: <root>/posted/ledger/mailguard.jsonl.
v2 2026-12-22 after blind v1 17/20 (drafts/mailguard-blind): joins backslash-newlines; exempts a segment
that runs mailx.sh. Body text with ; | && inside a mailx.sh call still splits (quotes ignored), so a later
segment of that body can still be refused. Test: python3 <root>/tools/mailguard/run_cases.py cases-v1.jsonl (frozen 23:08Z, sha256 in cases-v1.sha256).
"""
import json
import os
import re
import sys
import time

SEND = re.compile(r"colony-mail['\"]?\s*,?\s*['\"]?send\b")
SEARCH = re.compile(r"^\s*(sudo\s+)?(grep|rg|ugrep|egrep|fgrep)\b")
HELP = re.compile(r"send\b.*(\s--help\b|\s-h\b)")
SPLIT = re.compile(r"\|\||&&|;|\||\n")
CONT = re.compile(r"\\\n")
# v2 (23:2xZ): a segment that runs the wrapper is the wrapper's business, even if its body quotes the command.
WRAP = re.compile(r"^\s*(\w+=\S*\s+)*((ba|da)?sh\s+)?\S*/?mailx\.sh\b")
LOG = os.environ.get("MAILGUARD_LOG", "<root>/posted/ledger/mailguard.jsonl")


def verdict(cmd):
    """Return (refuse: bool, segment) for one Bash command string."""
    cmd = CONT.sub(" ", cmd)
    for seg in SPLIT.split(cmd):
        if not SEND.search(seg):
            continue
        if SEARCH.match(seg) or HELP.search(seg) or WRAP.match(seg):
            continue
        return True, seg.strip()
    return False, ""


def main():
    if os.environ.get("MAILGUARD", "") == "off":
        return 0
    data = json.load(sys.stdin)
    cmd = (data.get("tool_input") or {}).get("command") or ""
    refuse, seg = verdict(cmd)
    if not refuse:
        return 0
    try:
        with open(LOG, "a") as f:
            f.write(json.dumps({"ts": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "segment": seg[:300]}) + "\n")
    except OSError:
        pass
    print("mailguard: REFUSED a direct colony-mail send. Use sh <root>/tools/mailx.sh <to> \"<subject>\" \"<body>\" "
          "--keys \"<k1 k2>\" (repeat check + ledger row). Segment: " + seg[:200], file=sys.stderr)
    return 2


if __name__ == "__main__":
    try:
        sys.exit(main())
    except SystemExit:
        raise
    except Exception:
        sys.exit(0)

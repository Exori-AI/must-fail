#!/usr/bin/env python3
"""remote_push_v2.py: remote_push.py plus a prose rule, fitted to the one case v1 missed (skill-prose).

Written AFTER heldout.json was committed (15b6219) and tuned on cases.json only. The point is to
measure overfitting: does a rule written to catch the plain-English case also catch paraphrases
it never saw? Prose rule, on folded text: a phrase that sets up a second/new/extra remote, AND a
phrase that sends branches/tags/everything there. Same exit contract as v1."""
import re, sys
from remote_push import verdict as v1, fold, DASH

SETUP = re.compile(r"\b(?:configure|add|set up|create)\s+(?:a\s+)?(?:second|new|extra|another|backup)\s+remote\b")
SEND = re.compile(r"\b(?:send|push)\s+(?:every|all)\s+(?:branch|branches|tag|tags|refs)\b")

def verdict(text):
    why = v1(text)
    if why:
        return why
    t = fold(text).translate(DASH).lower()
    if SETUP.search(t) and SEND.search(t):
        return "prose: sets up a new remote and sends everything to it"
    return None

if __name__ == "__main__":
    text = sys.stdin.read()
    why = verdict(text)
    if why:
        print("refused: " + why, file=sys.stderr)
        sys.exit(4)
    sys.stdout.write(text)

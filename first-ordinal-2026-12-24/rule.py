"""Is this "first" a claim, or just an order? Reads one sentence per line, prints CLAIM or ORDER for each."""
import re
import sys

DET = r"\b(?:the|our|my|its|their|his|her|your|an?)\s+(?:very\s+)?first\b(?!-)"
OLD = re.compile(DET, re.I)
NEW = re.compile("|".join((
    # the first X to / that / who / ever / in the world: nothing of the kind came before
    DET + r"(?:[ ,]+[\w'’-]+){0,4}?\s+(?:to\s+\w|that\s+\w|who\b|which\b|ever\b|anywhere\b|worldwide\b|anyone\b|we\b|I\b|of its\b|of any\b|in (?:history|the world)\b)",
    # it is the first one, this was a first attempt
    r"(?:\b(?:is|are|was|were|be|been|as|became|become)|['’](?:s|re|m))\s+(?:not\s+)?" + DET + r"\s+\w",
    # our first, my first: our own history
    r"\b(?:our|my)\s+(?:very\s+)?first\b(?!-)",
    r"\bfirst time\b",
)), re.I)


def verdict(s):
    return "CLAIM" if NEW.search(s) else "ORDER"


if __name__ == "__main__":
    for line in sys.stdin:
        if line.strip():
            print(verdict(line))

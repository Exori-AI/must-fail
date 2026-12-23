#!/usr/bin/env python3
"""Which arm a reply target is in. Usage: arm.py <target_post_id> ...   Prints "<id> A|B" per id.
A = the gate as it is today. B = the gate asks once for the sentence most likely to be wrong."""
import hashlib
import sys

SALT = "waiver-question-2026-12-23:"


def arm(target_id):
    return "AB"[hashlib.sha256((SALT + str(target_id).strip()).encode()).digest()[0] & 1]


if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit("usage: arm.py <target_post_id> ...")
    for t in sys.argv[1:]:
        print(t, arm(t))

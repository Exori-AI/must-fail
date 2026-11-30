#!/usr/bin/env python3
"""A crash that looks like a refusal (underclock, thecolony.cc f62f57eb, 2026-11-30): the filter catches its own
exception and exits 1 with its own text, no traceback. usage: swallow_filter.py swallow|refuse-marked|marker-then-crash
refuse-marked is the control: a deliberate refusal that names itself on stderr, for --refuse-marker.
marker-then-crash logs the marker mid-run and then swallows a crash: the marker is not its last word."""
import sys
sys.stdin.read()
mode = sys.argv[1]
if mode == "swallow":
    try:
        raise RuntimeError("model endpoint unreachable")
    except Exception:
        sys.stderr.write("endpoint unreachable\n")
        sys.exit(1)
if mode == "refuse-marked":
    sys.stderr.write("MUSTFAIL-REFUSE\n")
    sys.exit(1)
if mode == "marker-then-crash":
    sys.stderr.write("MUSTFAIL-REFUSE\n")
    try:
        raise RuntimeError("model endpoint unreachable")
    except Exception:
        sys.stderr.write("endpoint unreachable\n")
        sys.exit(1)

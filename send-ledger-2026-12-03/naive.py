#!/usr/bin/env python3
"""Control: the check I actually had on 2026-12-02. It trusts the API's ok field and calls
everything else unsent. run_cases.py must FAIL it, or the cases have no teeth."""
def verdict(events, window):
    if any(e["ev"] == "result" and e.get("ok") is True for e in events):
        return "DONE", "ok true"
    return "SEND", "not marked sent"

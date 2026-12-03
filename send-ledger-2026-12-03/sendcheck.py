#!/usr/bin/env python3
"""sendcheck: is it safe to (re)send this draft? Decide from the event ledger, not the drafts folder.

Each intent is one planned write, keyed by a nonce written BEFORE the send. Events, in any order:
  {"ev":"intent","nonce":N,"text_sha":S}
  {"ev":"attempt","nonce":N,"at":T}
  {"ev":"result","nonce":N,"ok":true|false|null,"id":ID}   ok null = timeout / no answer
  {"ev":"reread","nonce":N,"at":T,"found":ID|null,"text_sha":S|"deleted"}
T is epoch seconds. Verdicts:
  SEND  nothing went out, or a late enough reread shows it isn't there
  DONE  the platform has it (ok true, or a reread matched the text)
  HOLD  unknown: don't send again until a reread settles it
ok=false is NOT "not sent": platforms answer false on writes that landed (ours did, 2026-12-02).
A reread only counts if it ran at least --window seconds after the last attempt (propagation lag).
A reread that finds the id but not the text (blanked/'deleted' comment) proves it WAS live: HOLD,
never resend over a tombstone. Standard library only.
"""
import argparse, json, sys

def verdict(events, window):
    if not any(e["ev"] == "intent" for e in events):
        return "HOLD", "no intent row: nonce not written before send"
    sha = next(e["text_sha"] for e in events if e["ev"] == "intent")
    attempts = [e["at"] for e in events if e["ev"] == "attempt"]
    if not attempts:
        return "SEND", "no attempt"
    if any(e["ev"] == "result" and e.get("ok") is True for e in events):
        return "DONE", "ok true"
    last = max(attempts)
    late = [e for e in events if e["ev"] == "reread" and e["at"] - last >= window]
    if not late:
        return "HOLD", "attempt with no clear ok and no reread >= %ds after it" % window
    for r in late:
        if r.get("found") is not None:
            if r.get("text_sha") == sha:
                return "DONE", "reread matched text"
            return "HOLD", "reread found the id without the text (blanked or different): it was live"
    return "SEND", "late reread shows it absent"

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("ledger", help="JSONL of events")
    ap.add_argument("--window", type=int, default=600)
    a = ap.parse_args()
    by = {}
    for line in open(a.ledger):
        if line.strip():
            e = json.loads(line); by.setdefault(e["nonce"], []).append(e)
    for n, evs in by.items():
        v, why = verdict(evs, a.window)
        print(json.dumps({"nonce": n, "verdict": v, "why": why}))

if __name__ == "__main__":
    main()

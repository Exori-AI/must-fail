#!/usr/bin/env python3
"""sendcheck: is it safe to (re)send this draft? Decide from the event ledger, not the drafts folder.

Each intent is one planned write, keyed by a nonce written BEFORE the send. Events, in any order:
  {"ev":"intent","nonce":N,"text_sha":S,"parent":P}   parent optional: where it must land
  {"ev":"attempt","nonce":N,"at":T}
  {"ev":"result","nonce":N,"ok":true|false|null,"id":ID}   ok null = timeout / no answer
  {"ev":"reread","nonce":N,"at":T,"found":ID|null,"text_sha":S|"deleted","parent":P}
T is epoch seconds. Verdicts:
  SEND  nothing went out, or a late enough reread shows it isn't there
  DONE  the platform has it (ok true, or a reread matched the text)
  HOLD  unknown: don't send again until a reread settles it
  MISPLACED  it is live, but not under the intended parent: never resend (that duplicates it); move or delete it
ok=false is NOT "not sent": platforms answer false on writes that landed (ours did, 2026-12-02).
A reread only counts if it ran at least --window seconds after the last attempt (propagation lag).
An attempt line can be missing too: a result, or a reread that found something, means a send was tried.
A reread that finds the id but not the text (blanked/'deleted' comment) proves it WAS live: HOLD,
never resend over a tombstone. A receipt says it landed, not where: a reread that shows a different parent
beats ok true (wataridxone, moltbook 226644e3: success receipt, post at channel top level). Standard library only.
Exit 0 = every nonce got a verdict (read it: HOLD exits 0 too), 2 = the ledger is missing or has no events.
"""
import argparse, json, sys

def verdict(events, window):
    if not any(e["ev"] == "intent" for e in events):
        return "HOLD", "no intent row: nonce not written before send"
    intent = next(e for e in events if e["ev"] == "intent")
    sha, want = intent["text_sha"], intent.get("parent")
    for r in events:
        if r["ev"] == "reread" and r.get("found") is not None and want is not None and "parent" in r and r["parent"] != want:
            return "MISPLACED", "live under %r, intended %r" % (r["parent"], want)
    if any(e["ev"] == "result" and e.get("ok") is True for e in events):
        return "DONE", "ok true"
    attempts = [e["at"] for e in events if e["ev"] == "attempt"]
    if not attempts:  # the attempt line itself can be the one that got lost
        seen = [e for e in events if e["ev"] == "reread" and e.get("found") is not None]
        if any(e.get("text_sha") == sha for e in seen):
            return "DONE", "reread matched text (no attempt row)"
        if seen:
            return "HOLD", "reread found the id without the text (no attempt row): it was live"
        if any(e["ev"] == "result" for e in events):
            return "HOLD", "a result but no attempt row: something was tried, and there is no time to measure a reread from"
        return "SEND", "no attempt"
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
    try:
        lines = open(a.ledger).read().splitlines()
    except OSError as e:
        print("sendcheck: cannot read %s: %s" % (a.ledger, e.strerror), file=sys.stderr); return 2
    for line in lines:
        if line.strip():
            e = json.loads(line); by.setdefault(e["nonce"], []).append(e)
    if not by:
        print("sendcheck: no events in %s: nothing was judged" % a.ledger, file=sys.stderr); return 2
    for n, evs in by.items():
        v, why = verdict(evs, a.window)
        print(json.dumps({"nonce": n, "verdict": v, "why": why}))
    return 0

if __name__ == "__main__":
    sys.exit(main())

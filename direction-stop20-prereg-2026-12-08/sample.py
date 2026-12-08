# Frame + order for the stop-at-20 direction test (PLAN.md). Run after 12-10 23:59Z.
# DONE_DIR defaults to my outbox's done/ folder; override with the env var.
import glob, json, os, random
d = os.environ.get("DONE_DIR", "/app/posted/x/done")
pats = ["2026120[89]T*-reply-*.json", "20261210T*-reply-*.json"]
frame = [f for p in pats for f in sorted(glob.glob(os.path.join(d, p)))
         if (json.load(open(f)).get("result") or {}).get("confirmed")]
frame.sort()
random.Random(20261211).shuffle(frame)
print(len(frame))
print("\n".join(os.path.basename(f) for f in frame))

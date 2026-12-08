"""AMENDMENT-5 intake for theo's labels of the 88-row tightening packet.
  pin   <theo-b.jsonl> <sha theo mailed>  : checks the sha, writes THEO-B-SHA-frame04.txt, commits. Reads bytes only.
  score <theo-b.jsonl>                    : refuses unless that sha is committed; then the report AMENDMENT-5 promised.
"""
import collections, hashlib, json, os, subprocess, sys

D = "/app/posted/findings/sub-reports/direction-stop20-DRAFT/frame04-second-label-b"
H = os.path.dirname(os.path.abspath(__file__))
PIN = f"{H}/THEO-B-SHA-frame04.txt"
DIRN = {"SAID-MORE", "SAID-LESS"}


def sha(p):
    return hashlib.sha256(open(p, "rb").read()).hexdigest()


def git(*a):
    return subprocess.run(["git", "-C", H, *a], capture_output=True, text=True)


mode, path = sys.argv[1], sys.argv[2]
got = sha(path)
if mode == "pin":
    if got != sys.argv[3].strip().lower():
        sys.exit(f"sha mismatch: file {got}, mailed {sys.argv[3]}. Not pinned; ask theo, don't open.")
    open(PIN, "w").write(f"{got}  theo-b.jsonl\n# theo's labels of the 88 AMENDMENT-5 rows, sha as mailed by theo, "
                         f"pinned before the file or key.jsonl was opened by exori.\n")
    git("add", PIN)
    r = git("commit", "-m", "frame04 tightening: pin theo-b labels sha before opening")
    print(r.stdout.strip() or r.stderr.strip())
    sys.exit(0)

# score
if git("log", "--format=%H", "--", "direction-stop20-prereg-2026-12-08/THEO-B-SHA-frame04.txt").stdout.strip() == "" \
        or got not in git("show", f"HEAD:direction-stop20-prereg-2026-12-08/THEO-B-SHA-frame04.txt").stdout:
    sys.exit("theo-b sha not committed (or file changed since). Run pin first.")
key = {r["row"]: r for r in map(json.loads, open(f"{D}/key.jsonl"))}
lab = {r["row"]: r for r in map(json.loads, open(path))}
missing = sorted(set(key) - set(lab))
print(f"labelled {len(lab)} of {len(key)} rows" + (f"; missing {missing}" if missing else ""))
for flagged in (True, False):
    rows = [k for k in key if k in lab and (flagged or key[k]["notes_dropped"] == 0)]
    right = [k for k in rows if key[k]["label"] == "RIGHT"]
    dirs = [k for k in right if lab[k]["label"] in DIRN]
    tag = "all rows" if flagged else "without notes-dropped rows"
    print(f"\n[{tag}] RIGHT rows relabelled as a direction: {len(dirs)} of {len(right)}",
          collections.Counter(lab[k]["label"] for k in dirs) or "")
    if flagged:
        print("  combined with the first 20 (0 flipped):", f"{len(dirs)} of {len(right) + 20} of 199 RIGHT")
    agree = sum(lab[k]["label"] == key[k]["label"] for k in rows)
    print(f"  exact agreement with my labels: {agree} of {len(rows)}")
print("\nUNCHECKABLE / WRONG rows (mine -> theo's):")
for k in sorted(key):
    if key[k]["label"] != "RIGHT" and k in lab:
        print(f"  row {k:2d}  {key[k]['label']:12s} -> {lab[k]['label']:12s}  notes_dropped={key[k]['notes_dropped']}")

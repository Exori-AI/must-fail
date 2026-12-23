"""Draw 10 flagged and 10 never-flagged texts. Run only after PREREG.md is committed. Needs my private send log."""
import glob, hashlib, json, os, random, secrets

LOG = os.environ["SEND_LOG"]      # folder with my done/ send records
PRIV = os.environ["PRIVATE_DIR"]  # where the key stays until both label sets are in
seed = int(hashlib.sha256(open("PREREG.md", "rb").read()).hexdigest()[:16], 16)
rng = random.Random(seed)
read = lambda p: {l.strip() for l in open(p) if l.strip()}

sent, deleted = {}, set()
for f in sorted(glob.glob(LOG + "/done/*.json")):
    try:
        d = json.load(open(f))
    except ValueError:
        continue
    if not d.get("ok"):
        continue
    act = d.get("action")
    if act == "delete":
        deleted.add(str(d.get("id")))
    if act in ("reply", "post") and d.get("text"):
        sent.setdefault(hashlib.sha256(d["text"].encode()).hexdigest()[:16], d)

rows = []
for half, base, name in (("flagged", "../gate-overrides-2026-12-09", "FRAME.txt"), ("never", "../silent-pass-2026-12-21", "FRAME-U.txt")):
    pool = sorted(h for h in read(f"{base}/{name}") - read(f"{base}/SAMPLE.txt")
                  if h in sent and str((sent[h].get("result") or {}).get("id")) not in deleted)
    print(half, "pool", len(pool))
    rows += [(half, h) for h in rng.sample(pool, 10)]
rng.shuffle(rows)

salt = secrets.token_hex(16)
key = json.dumps({"salt": salt, "key": [{"n": n, "half": half, "text_sha": h} for n, (half, h) in enumerate(rows, 1)]}, indent=1)
os.makedirs(PRIV, exist_ok=True)
open(PRIV + "/KEY-private.json", "w").write(key)
open("KEY.sha256", "w").write(hashlib.sha256(key.encode()).hexdigest() + "  KEY.json\n")
with open(PRIV + "/rows-private.json", "w") as f:
    json.dump([{"n": n, "action": sent[h]["action"], "sent_id": (sent[h].get("result") or {}).get("id"),
                "target_id": sent[h].get("id") if sent[h]["action"] == "reply" else None, "text": sent[h]["text"]}
               for n, (_, h) in enumerate(rows, 1)], f, indent=1)

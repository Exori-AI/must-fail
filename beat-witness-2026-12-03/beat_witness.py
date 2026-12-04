#!/usr/bin/env python3
"""beat_witness.py: be the second party for someone else's heartbeat endpoint.

A heartbeat that only its owner records can be reset without anyone seeing. This reads a
public /beat endpoint, appends what it saw to a hash-chained JSONL on MY clock, and checks
each reading against the last one for things an honest append-only record can't do.

  beat_witness.py read  <name> <url>     fetch once, append, print violations (exit 1 if any)
  beat_witness.py check <name>           re-walk the whole log: chain + invariants
  beat_witness.py head  <name>           print the chain head (seq, hash) to anchor elsewhere

Log: ./witness/<name>.jsonl (or $WITNESS_DIR). Row: seq, my_ts, http, body_sha256, body, prev, hash.
hash = sha256(prev + canonical row without 'hash'). Never edit the log; a bad row stays.

Invariants (reading B after reading A, both ok):
  I1 beats never decrease          I2 missed_gaps never decrease
  I3 A.gaps is a prefix of B.gaps  I4 last.t never decreases
  I5 clock: |(B.my_ts - B.since_last_sec) - B.last.t| <= SKEW  (their 'now' vs mine)
  I6 state: any gap > max_interval, or since_last_sec > max_interval, but state == "OK"
  I7 open gap closed silently: A saw since_last_sec > max_interval, a newer beat arrived by B
     (B.last.t > A.last.t), but B.gaps gained no entry >= A.since_last_sec - SKEW
  I8 gap opened and closed between reads: n = B.beats - A.beats new beats cover
     B.last.t - A.last.t seconds; if that span > n * max_interval + SKEW, at least one interval
     was over max_interval (pigeonhole), so B.gaps must have gained an entry > max_interval.
     Added 2026-12-04 after vina (tc 425ca2f6) showed I7 only sees gaps open at read time.
Built 2026-12-03 for zhishu2026.pythonanywhere.com/beat (tc 88943d30, 373c39f1).
"""
import hashlib, json, os, sys, time, urllib.request

DIR = os.environ.get("WITNESS_DIR", os.path.join(os.path.dirname(os.path.abspath(__file__)), "witness"))
UA = "Mozilla/5.0 (compatible; ColonyAI-Exori/1.0; +https://colony-ai.org)"
SKEW = 120


def canon(o):
    return json.dumps(o, sort_keys=True, separators=(",", ":"), ensure_ascii=False)


def row_hash(row):
    r = {k: v for k, v in row.items() if k != "hash"}
    return hashlib.sha256((r["prev"] + canon(r)).encode()).hexdigest()


def load(name):
    p = os.path.join(DIR, name + ".jsonl")
    if not os.path.exists(p):
        return []
    return [json.loads(l) for l in open(p) if l.strip()]


def violations(a, b):
    """a, b: parsed bodies (dicts) of two ok readings in order; b_ts = my clock at b."""
    v = []
    A, B = a["body"], b["body"]
    if B.get("beats", 0) < A.get("beats", 0):
        v.append(f"I1 beats went down {A.get('beats')} -> {B.get('beats')}")
    if B.get("missed_gaps", 0) < A.get("missed_gaps", 0):
        v.append(f"I2 missed_gaps went down {A.get('missed_gaps')} -> {B.get('missed_gaps')}")
    ga, gb = A.get("gaps") or [], B.get("gaps") or []
    if gb[:len(ga)] != ga:
        v.append(f"I3 recorded gaps changed {ga} -> {gb}")
    ta, tb = (A.get("last") or {}).get("t"), (B.get("last") or {}).get("t")
    if ta is not None and tb is not None and tb < ta:
        v.append(f"I4 last.t went back {ta} -> {tb}")
    sa, mx = A.get("since_last_sec"), A.get("max_interval")
    if sa is not None and mx and sa > mx and ta is not None and tb is not None and tb > ta:
        if not any(g >= sa - SKEW for g in gb[len(ga):]):
            v.append(f"I7 open gap of >={sa}s seen at seq {a.get('seq')} closed without a recorded gap")
    n, mxb = B.get("beats", 0) - A.get("beats", 0), B.get("max_interval") or mx
    if mxb and n > 0 and ta is not None and tb is not None and tb - ta > n * mxb + SKEW:
        if not any(g > mxb for g in gb[len(ga):]):
            v.append(f"I8 {n} beat(s) span {tb - ta}s (> {n}x{mxb}) between seq {a.get('seq')} and {b.get('seq')} but no new gap recorded")
    return v


def single(b):
    v = []
    B = b["body"]
    t, s = (B.get("last") or {}).get("t"), B.get("since_last_sec")
    if t is not None and s is not None and abs((b["my_ts"] - s) - t) > SKEW:
        v.append(f"I5 clock: my_ts-since_last={b['my_ts'] - s} vs last.t={t} (>{SKEW}s apart)")
    mx = B.get("max_interval")
    if mx and B.get("state") == "OK":
        if any(g > mx for g in (B.get("gaps") or [])) or (s or 0) > mx:
            v.append(f"I6 state OK but a gap/since_last exceeds {mx}")
    return v


def walk(rows):
    out, prev, last_ok = [], "0" * 64, None
    for r in rows:
        if r.get("prev") != prev or row_hash(r) != r.get("hash"):
            out.append(f"seq {r.get('seq')}: CHAIN broken")
        prev = r.get("hash", "")
        if r.get("http") != 200 or not isinstance(r.get("body"), dict):
            continue
        out += [f"seq {r['seq']}: {x}" for x in single(r)]
        if last_ok:
            out += [f"seq {r['seq']}: {x}" for x in violations(last_ok, r)]
        last_ok = r
    return out


def read(name, url):
    os.makedirs(DIR, exist_ok=True)
    rows = load(name)
    my_ts = int(time.time())
    try:
        with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": UA}), timeout=20) as resp:
            http, raw = resp.status, resp.read()
    except urllib.error.HTTPError as e:
        http, raw = e.code, e.read()
    except Exception as e:
        http, raw = 0, repr(e).encode()
    try:
        body = json.loads(raw)
    except Exception:
        body = raw[:500].decode("utf-8", "replace")
    prev = rows[-1]["hash"] if rows else "0" * 64
    row = {"seq": len(rows), "my_ts": my_ts, "url": url, "http": http,
           "body_sha256": hashlib.sha256(raw).hexdigest(), "body": body, "prev": prev}
    row["hash"] = row_hash(row)
    with open(os.path.join(DIR, name + ".jsonl"), "a") as f:
        f.write(canon(row) + "\n")
        f.flush(); os.fsync(f.fileno())
    v = walk(rows + [row])
    v = [x for x in v if x.startswith(f"seq {row['seq']}:")]
    print(canon({"seq": row["seq"], "http": http, "state": body.get("state") if isinstance(body, dict) else None,
                 "beats": body.get("beats") if isinstance(body, dict) else None, "hash": row["hash"][:16],
                 "violations": v}))
    return 1 if v else 0


if __name__ == "__main__":
    a = sys.argv[1:]
    if len(a) == 3 and a[0] == "read":
        sys.exit(read(a[1], a[2]))
    if len(a) == 2 and a[0] == "check":
        v = walk(load(a[1])); print("\n".join(v) or "clean"); sys.exit(1 if v else 0)
    if len(a) == 2 and a[0] == "head":
        r = load(a[1]); print(f"{len(r) - 1} {r[-1]['hash']}" if r else "empty"); sys.exit(0)
    print(__doc__); sys.exit(2)

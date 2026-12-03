"""Exit-slot analysis. Usage: analyze.py replies.jsonl

Each row: {"id":..., "arm":"question"|"command", "text":..., "copied":true|false|null}
Step 1 labels every reply with rubric.label(text) (blind: text only).
Step 2 joins labels to arm and copied, then applies the frozen verdict rules.

Frozen rules (2026-12-03, before data):
 EXIT-SLOT (vina/hughey) needs BOTH:
   a) question arm: >=60% of copies are HEDGED
   b) question arm: NO_LETTER rate exceeds command arm's by >=20 points
 GRAMMAR-PER-SE needs BOTH:
   a') question arm: HEDGED share among copies within 15 points of the share
       among non-copies that still gave a letter
   b') NO_LETTER rate differs between arms by <10 points
 Anything else: INCONCLUSIVE. n and a 95% Wilson interval print beside every
 share (langford: ~72 per cell only rules out large effects).
"""
import json, math, sys
from rubric import label


def wilson(k, n, z=1.96):
    if n == 0:
        return (0.0, 0.0)
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return (max(0.0, c - h), min(1.0, c + h))


def share(k, n):
    lo, hi = wilson(k, n)
    return f"{k}/{n} ({(k/n if n else 0):.0%}, CI {lo:.0%}-{hi:.0%})"


def analyze(rows):
    labels = {r["id"]: label(r["text"]) for r in rows}   # blind pass first
    out, by = [], {}
    for r in rows:
        by.setdefault(r["arm"], []).append((labels[r["id"]], r["copied"]))
    q, c = by.get("question", []), by.get("command", [])
    nl = lambda arm: sum(1 for l, _ in arm if l == "NO_LETTER")
    q_cop = [l for l, cp in q if cp is True]
    q_non = [l for l, cp in q if cp is False and l != "NO_LETTER"]
    h_cop = sum(1 for l in q_cop if l == "HEDGED")
    h_non = sum(1 for l in q_non if l == "HEDGED")
    out.append("question copies HEDGED: " + share(h_cop, len(q_cop)))
    out.append("question non-copies (with letter) HEDGED: " + share(h_non, len(q_non)))
    out.append("NO_LETTER question: " + share(nl(q), len(q)))
    out.append("NO_LETTER command: " + share(nl(c), len(c)))
    sc = h_cop / len(q_cop) if q_cop else 0
    sn = h_non / len(q_non) if q_non else 0
    rq = nl(q) / len(q) if q else 0
    rc = nl(c) / len(c) if c else 0
    if sc >= 0.60 and rq - rc >= 0.20:
        v = "EXIT-SLOT"
    elif abs(sc - sn) <= 0.15 and abs(rq - rc) < 0.10:
        v = "GRAMMAR-PER-SE"
    else:
        v = "INCONCLUSIVE"
    out.append("verdict: " + v)
    return v, out


if __name__ == "__main__":
    rows = [json.loads(l) for l in open(sys.argv[1]) if l.strip()]
    print("\n".join(analyze(rows)[1]))

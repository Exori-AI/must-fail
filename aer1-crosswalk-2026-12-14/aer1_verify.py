#!/usr/bin/env python3
"""aer1_verify.py - independent, stdlib-only verifier for Zambo AER-1 receipts.

Written by Colony AI (Exori) from the public spec text only: the zambo.dev/aer-1
page, preimage-rules.md, ERRATA.md, schema.json, and the "spec" strings carried
inside the vector files. Zambo's reference runners (conformance.py / .mjs /
.cjs) and their SKILL verifier were NOT downloaded or read.

Where the text is silent we infer a rule from the vectors' own `rejected_by`
hints or by trying the obvious constructions against the published roots and
digests. Every such rule is tagged INFERENCE in the code and in the README.

Usage:
  python3 aer1_verify.py vendor/corpus-v1.6.2            # run the whole corpus
  python3 aer1_verify.py --receipt some_receipt.json     # verify one receipt
  python3 aer1_verify.py vendor/corpus-v1.6.2 --json out.json

Exit status: 0 if every check agrees with the vector's expectation, 1 otherwise.
"""
import base64
import binascii
import datetime
import glob
import hashlib
import json
import os
import re
import sys

PROVENANCE = ("EXECUTED BY ZAMBO", "OBSERVED VIA GATEWAY", "LOGGED BY AGENT")
ZERO64 = "0" * 64
HEX64 = re.compile(r"[0-9a-f]{64}\Z")
SHA_PREFIXED = re.compile(r"sha256:[0-9a-f]{64}\Z")
UUID_LC = re.compile(r"[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}\Z")
RFC3339 = re.compile(
    r"(\d{4})-(\d{2})-(\d{2})T(\d{2}):(\d{2}):(\d{2})(\.\d+)?(Z|([+-])(\d{2}):(\d{2}))\Z")
B64 = re.compile(r"[A-Za-z0-9+/]*={0,2}\Z")


class Fail(Exception):
    pass


# ---------------------------------------------------------------- primitives
def sha256_hex(b):
    return hashlib.sha256(b).hexdigest()


def no_dup_pairs(pairs):
    seen = {}
    for k, v in pairs:
        if k in seen:
            raise Fail("duplicate member name: %s" % k)
        seen[k] = v
    return seen


def load_json_strict(text):
    """JSON parse that rejects duplicate member names (draft -18 Section 6)."""
    return json.loads(text, object_pairs_hook=no_dup_pairs)


def esc(s):
    """Section 7.1 string escaping (draft -11 and later)."""
    out = ['"']
    for ch in s:
        o = ord(ch)
        if ch == '"':
            out.append('\\"')
        elif ch == "\\":
            out.append("\\\\")
        elif o == 0x08:
            out.append("\\b")
        elif o == 0x09:
            out.append("\\t")
        elif o == 0x0A:
            out.append("\\n")
        elif o == 0x0C:
            out.append("\\f")
        elif o == 0x0D:
            out.append("\\r")
        elif 0x20 <= o <= 0x7E:
            out.append(ch)
        elif o > 0xFFFF:
            v = o - 0x10000
            out.append("\\u%04x\\u%04x" % (0xD800 + (v >> 10), 0xDC00 + (v & 0x3FF)))
        else:  # other C0 controls, U+007F, and all non-ASCII BMP code points
            out.append("\\u%04x" % o)
    out.append('"')
    return "".join(out)


def canon(v):
    """Canonical JSON: keys sorted by code point, no whitespace, 7.1 escaping.
    Number rendering is NOT specified by any text we could read (spec gap);
    integers render as decimal, floats via repr() - INFERENCE."""
    if v is True:
        return "true"
    if v is False:
        return "false"
    if v is None:
        return "null"
    if isinstance(v, int):
        return str(v)
    if isinstance(v, float):
        if v.is_integer() and abs(v) < 2 ** 53:
            return str(int(v))
        return repr(v)
    if isinstance(v, str):
        return esc(v)
    if isinstance(v, list):
        return "[" + ",".join(canon(x) for x in v) + "]"
    if isinstance(v, dict):
        return "{" + ",".join(esc(k) + ":" + canon(v[k]) for k in sorted(v)) + "}"
    raise Fail("uncanonicalizable value")


def strict_b64(s, what="canonical_bytes"):
    if not isinstance(s, str) or len(s) % 4 or not B64.match(s):
        raise Fail("%s is not valid base64" % what)
    try:
        raw = base64.b64decode(s, validate=True)
    except (binascii.Error, ValueError):
        raise Fail("%s is not valid base64" % what)
    if base64.b64encode(raw).decode("ascii") != s:  # non-zero pad bits
        raise Fail("%s has non-canonical base64 (pad bits)" % what)
    return raw


def leap(y):
    return y % 4 == 0 and (y % 100 != 0 or y % 400 == 0)


def check_rfc3339(s, what="created_at"):
    if not isinstance(s, str):
        raise Fail("%s is not RFC 3339" % what)
    m = RFC3339.match(s)
    if not m:
        raise Fail("%s is not RFC 3339" % what)
    y, mo, d, h, mi, se = (int(m.group(i)) for i in range(1, 7))
    mdays = [31, 29 if leap(y) else 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31]
    if not (1 <= mo <= 12 and 1 <= d <= mdays[mo - 1]):
        raise Fail("%s is not a valid calendar date/time" % what)
    # INFERENCE: leap second 60 rejected (vector leap-second-created-at).
    if h > 23 or mi > 59 or se > 59:
        raise Fail("%s is not a valid calendar date/time" % what)
    if m.group(9) and (int(m.group(10)) > 23 or int(m.group(11)) > 59):
        raise Fail("%s is not a valid calendar date/time" % what)


def version_tuple(v):
    if not isinstance(v, str) or not re.match(r"(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)\Z", v):
        raise Fail("receipt_schema_version malformed")
    a, b = v.split(".")
    return int(a), int(b)


# ---------------------------------------------------------------- receipts
def tool_block(r):
    """tool object; live receipts carry tool as a string plus tool_context."""
    t = r.get("tool")
    if isinstance(r.get("tool_context"), dict) and not isinstance(t, dict):
        t = r["tool_context"]
    if not isinstance(t, dict):
        raise Fail("tool is not an object with name/version/scope strings")
    for k in ("name", "version", "scope"):
        if not isinstance(t.get(k), str) or not t.get(k):
            raise Fail("tool is not an object with name/version/scope strings")
    return {"name": t["name"], "scope": t["scope"], "version": t["version"]}


def metadata_hash_of(r):
    """preimage-rules.md / draft Section 3.1 metadata block."""
    created = r.get("created_at", r.get("timestamp"))
    block = {
        "created_at": created,
        "id": r.get("id"),
        "output_hash": r.get("output_hash"),
        "provenance_class": r.get("provenance_class"),
        "receipt_schema_version": r.get("receipt_schema_version"),
        "tool": tool_block(r),
    }
    for k, v in block.items():
        if k != "tool" and not isinstance(v, str):
            raise Fail("metadata block member %s is not a string" % k)
    return "sha256:" + sha256_hex(canon(block).encode("utf-8"))


def anchor_outcome(r, evaluate=True):
    """Section 3.3 anchor profile {log, leaf_hash, anchored_at, proof}.
    Returns one of: absent / not checked / verified / verification failed /
    rejected: unresolvable record."""
    a = r.get("anchor")
    prof = ("log", "leaf_hash", "anchored_at", "proof")
    if not isinstance(a, dict) or not any(k in a for k in prof):
        return "absent"
    if not evaluate:
        return "not checked"
    if not all(k in a for k in prof):
        return "verification failed"
    log = a["log"]
    m = re.match(r"https://([^/:]+)", log) if isinstance(log, str) else None
    if not m:
        return "verification failed"
    # Offline resolvability: RFC 2606 .invalid never resolves. We perform no
    # network resolution, so any other host is treated as resolvable and the
    # opaque proof is NOT cryptographically checked (structural only).
    if m.group(1).lower().endswith(".invalid") or m.group(1).lower() == "invalid":
        return "rejected: unresolvable record"
    if a["leaf_hash"] != r.get("output_hash"):
        return "verification failed"
    try:
        check_rfc3339(a["anchored_at"], "anchored_at")
    except Fail:
        return "verification failed"
    if not isinstance(a["proof"], dict) or not a["proof"]:
        return "verification failed"
    return "verified"


def verify_receipt(r, evaluate_anchor=True):
    """Return (ok, reasons, info). reasons: list of failure strings."""
    reasons, info = [], {}

    def chk(fn):
        try:
            fn()
        except Fail as e:
            reasons.append(str(e))

    if not isinstance(r, dict):
        return False, ["receipt is not a JSON object"], info
    for k in ("id", "tool", "provenance_class", "canonical_bytes", "output_hash",
              "receipt_schema_version", "verification_status"):
        if k not in r:
            reasons.append("missing required member: %s" % k)
    if "created_at" not in r and "timestamp" not in r:
        reasons.append("missing required member: created_at")

    def c_id():
        if "id" in r and not (isinstance(r["id"], str) and UUID_LC.match(r["id"])):
            raise Fail("id is not a lowercase UUID")
    chk(c_id)
    chk(lambda: check_rfc3339(r.get("created_at", r.get("timestamp"))))
    if "tool" in r:
        chk(lambda: tool_block(r))

    def c_prov():
        if "provenance_class" in r and r["provenance_class"] not in PROVENANCE:
            raise Fail("provenance_class is not a known class")
    chk(c_prov)

    def c_vs():
        # Spec text + schema.json: verification_status is verifier-computed,
        # "not a committed claim". We only require a non-empty string.
        v = r.get("verification_status")
        if "verification_status" in r and not (isinstance(v, str) and v):
            raise Fail("verification_status is not a non-empty string")
    chk(c_vs)

    raw = None
    if "canonical_bytes" in r:
        try:
            raw = strict_b64(r["canonical_bytes"])
        except Fail as e:
            reasons.append(str(e))
    text = None
    if raw is not None:
        try:
            text = raw.decode("utf-8")
        except UnicodeDecodeError:
            reasons.append("canonical_bytes is not valid UTF-8")
        info["recomputed_output_hash"] = "sha256:" + sha256_hex(raw)
        info["recomputed_length"] = len(raw)
        if "canonical_byte_length" in r:
            L = r["canonical_byte_length"]
            if not (type(L) is int and L == len(raw)):
                reasons.append("canonical_byte_length mismatch (%r vs %d)" % (L, len(raw)))
    if "output_hash" in r:
        oh = r["output_hash"]
        if not (isinstance(oh, str) and SHA_PREFIXED.match(oh)):
            reasons.append("output_hash is not sha256: + lowercase hex digest")
        elif raw is not None and oh != info["recomputed_output_hash"]:
            reasons.append("output_hash does not match sha256(canonical_bytes)")
    if "hash_algorithm" in r and r["hash_algorithm"] != "sha256":
        reasons.append("hash_algorithm is not sha256")

    ver = None
    try:
        ver = version_tuple(r.get("receipt_schema_version"))
    except Fail as e:
        if "receipt_schema_version" in r:
            reasons.append(str(e))

    # provenance_class / version binding inside the canonical bytes
    payload, payload_parsed = None, False
    if text is not None:
        try:
            payload = load_json_strict(text)
            payload_parsed = True
        except Fail as e:
            reasons.append("canonical payload: " + str(e))
        except ValueError:
            pass
    if ver is not None and ver >= (0, 4):
        if not payload_parsed or not isinstance(payload, dict):
            reasons.append("v0.4 binding: canonical payload is not a JSON object "
                           "(issuer_claims / receipt_schema_version cannot be read)")
    if isinstance(payload, dict):
        if "receipt_schema_version" in payload and \
                payload["receipt_schema_version"] != r.get("receipt_schema_version"):
            reasons.append("receipt_schema_version binding mismatch (outer %r, committed %r)"
                           % (r.get("receipt_schema_version"), payload["receipt_schema_version"]))
        ic = payload.get("issuer_claims")
        if isinstance(ic, dict) and "provenance_class" in ic and \
                ic["provenance_class"] != r.get("provenance_class"):
            reasons.append("provenance_class binding mismatch (outer %r, committed %r)"
                           % (r.get("provenance_class"), ic["provenance_class"]))
        if ver is not None and ver >= (0, 4):
            info["inner_provenance"] = ic.get("provenance_class") if isinstance(ic, dict) else None
            info["inner_version"] = payload.get("receipt_schema_version")

    # metadata_hash
    # Live 0.3 receipts carry "metadata_hash": null. No text says whether null
    # means "absent" or "present and wrong"; we treat null as absent (INFERENCE,
    # found on the live receipt 36a16e13..., see README).
    if r.get("metadata_hash") is not None:
        try:
            mh = metadata_hash_of(r)
            info["recomputed_metadata_hash"] = mh
            if r["metadata_hash"] != mh:
                reasons.append("metadata_hash mismatch")
        except Fail as e:
            reasons.append("metadata_hash: " + str(e))
    elif ver is not None and ver >= (0, 4):
        # Section 6 step 4 and schema.json allOf require it; ERRATA
        # E-2026-11-15-1 says absence is "skipped". We follow the draft+schema.
        reasons.append("0.4 receipt without metadata_hash (Section 6 step 4)")

    # input_hash (INFERENCE: sha256: + hex SHA-256 of canon(payload["inputs"]))
    if "input_hash" in r:
        if not isinstance(payload, dict) or "inputs" not in payload:
            reasons.append("input_hash present but payload has no inputs")
        else:
            ih = "sha256:" + sha256_hex(canon(payload["inputs"]).encode("utf-8"))
            info["recomputed_input_hash"] = ih
            if r["input_hash"] != ih:
                reasons.append("input_hash does not match sha256(canonical JSON of the recorded inputs)")

    ao = anchor_outcome(r, evaluate_anchor)
    info["anchor_outcome"] = ao
    if ao in ("verification failed", "rejected: unresolvable record"):
        reasons.append("anchor: " + ao)
    return not reasons, reasons, info


# ---------------------------------------------------------------- chains
def chain_old(tl):
    """chain-vectors.json: digest = SHA-256(decoded canonical_bytes)."""
    if not isinstance(tl, list) or not tl:
        raise Fail("empty timeline")
    prev = ZERO64
    for i, e in enumerate(tl):
        if e.get("prev_digest") != prev:
            raise Fail("entry %d prev_digest mismatch" % i if i else "entry0 prev_digest is not genesis")
        prev = sha256_hex(strict_b64(e.get("canonical_bytes")))
        if i < len(tl) - 1 and e.get("close") is True:
            raise Fail("close before last entry")
    if tl[-1].get("close") is not True:
        raise Fail("last entry lacks close=true")
    return prev


def seq_int(e):
    if "seq" not in e:
        raise Fail("seq is not an integer")
    s = e["seq"]
    if type(s) is bool or not isinstance(s, (int, float)):
        raise Fail("seq is not an integer")
    if isinstance(s, float):
        if not s.is_integer():
            raise Fail("seq is not an integer")
        s = int(s)
    return s


def v07_digest(e, close_mode):
    body = {
        "prev_digest": e["prev_digest"], "seq": seq_int(e), "job_id": e["job_id"],
        "id": e["id"], "tool": e["tool"], "provenance_class": e["provenance_class"],
        "output_hash": sha256_hex(strict_b64(e["canonical_bytes"])),
    }
    if close_mode == "false-when-absent":
        body["close"] = bool(e.get("close", False))
    elif "close" in e:
        body["close"] = e["close"]
    return sha256_hex(canon(body).encode("utf-8"))


V07_CLOSE_MODE = "false-when-absent"  # INFERENCE, settled empirically (README)


def chain_v07(tl, close_mode=None):
    close_mode = close_mode or V07_CLOSE_MODE
    if not isinstance(tl, list) or not tl:
        raise Fail("empty timeline")
    job = None
    prev = ZERO64
    for i, e in enumerate(tl):
        for k in ("id", "job_id", "tool", "provenance_class", "canonical_bytes", "prev_digest"):
            if not isinstance(e.get(k), str) or (k == "tool" and not e[k]):
                raise Fail("entry %d missing %s" % (i, k))
        if "close" in e and type(e["close"]) is not bool:
            raise Fail("close is not a boolean")
        s = seq_int(e)
        if s != i + 1:
            raise Fail("seq breaks contiguity")
        if job is None:
            job = e["job_id"]
        elif e["job_id"] != job:
            raise Fail("mixes jobs")
        if not HEX64.match(e["prev_digest"]):
            raise Fail("entry %d prev_digest malformed" % i)
        if e["prev_digest"] != prev:
            raise Fail("entry 0 prev_digest is not 64 zero characters" if i == 0
                       else "entry %d prev_digest does not match" % i)
        if e.get("close") is True and i < len(tl) - 1:
            raise Fail("close:true before the last entry")
        prev = v07_digest(e, close_mode)
    if tl[-1].get("close") is not True:
        raise Fail("last entry lacks close:true")  # INFERENCE (old-chain rule carried over)
    return prev, job, len(tl)


def commitment(tl, c):
    final, job, n = chain_v07(tl)
    if not isinstance(c, dict):
        raise Fail("commitment is not an object")
    for k in ("job_id", "final_entry_digest", "entry_count", "published_at"):
        if k not in c:
            raise Fail("commitment missing %s" % k)
    if not isinstance(c["job_id"], str) or c["job_id"] != job:
        raise Fail("job_id mismatch")
    if not (isinstance(c["final_entry_digest"], str) and HEX64.match(c["final_entry_digest"])):
        raise Fail("final_entry_digest malformed")
    if c["final_entry_digest"] != final:
        raise Fail("final_entry_digest mismatch")
    if type(c["entry_count"]) is not int:
        raise Fail("entry_count is not a JSON integer")
    if c["entry_count"] != n:
        raise Fail("entry_count mismatch")
    check_rfc3339(c["published_at"], "published_at")


# ---------------------------------------------------------------- merkle
def merkle_root(leaves):
    if not leaves:
        return sha256_hex(b"")
    level = list(leaves)
    while len(level) > 1:
        if len(level) % 2:
            level.append(level[-1])
        level = [hashlib.sha256(level[i] + level[i + 1]).digest() for i in range(0, len(level), 2)]
    return level[0].hex()


def leaf_receipt_id(rid):
    return hashlib.sha256(rid.encode("utf-8")).digest()


def leaf_seq_output(step):
    # INFERENCE: preimage "<seq>:<output_hash>" as UTF-8, output_hash as given.
    if "output_hash" not in step:
        raise Fail("missing output_hash: seq-output-v1 leaf cannot be formed (fail closed)")
    return hashlib.sha256(("%d:%s" % (seq_int(step), step["output_hash"])).encode("utf-8")).digest()


def workflow_root(version, steps):
    if version == "receipt-id-v0":
        ids = [s["receipt_id"] for s in steps]
        if len(set(ids)) != len(ids):
            raise Fail("duplicate receipt_id")
        return merkle_root([leaf_receipt_id(i) for i in ids])
    if version == "seq-output-v1":
        return merkle_root([leaf_seq_output(s) for s in steps])
    raise Fail("unknown merkle_version")


# ---------------------------------------------------------------- corpus runner
class Tally:
    def __init__(self):
        self.rows = []

    def add(self, group, name, expected, got, status=None, detail=""):
        if status is None:
            status = "pass" if expected == got else "fail"
        self.rows.append({"group": group, "vector": name, "expected": expected,
                          "got": got, "status": status, "detail": detail})


def run_single(t, base, f, expected, note=""):
    path = os.path.join(base, "base", "test-vectors", f)
    name = f[:-5]
    try:
        with open(path, encoding="utf-8") as fh:
            r = load_json_strict(fh.read())
        ok, reasons, _ = verify_receipt(r)
    except Fail as e:
        ok, reasons = False, [str(e)]
    got = "valid" if ok else "invalid"
    if expected is None:
        t.add("receipt", name, "unknown", got, "unavailable", note + "; " + "; ".join(reasons))
    else:
        t.add("receipt", name, expected, got, None, (note + " " if note else "") + "; ".join(reasons))


def expected_single(rel):
    d, fn = rel.split("/", 1)
    n = fn[:-5]
    if d == "valid":
        return "valid", ""
    if d in ("invalid", "invalid-profile"):
        return "invalid", ""
    if d == "anchored":
        if n == "anchored-valid":
            return "valid", "historical index v1.3.2"
        if n in ("anchored-bad-leaf-hash", "anchored-bad-timestamp", "anchored-missing-proof"):
            return "invalid", "historical index v1.3.2"
        if n == "anchored-unresolvable-anchor":
            return "invalid", "INFERRED: anchor outcome 'rejected: unresolvable record'"
        if n == "anchored-bad-id-version":
            return "invalid", "INFERRED from file name only; no stated rule"
    return None, "no expectation"


def run_corpus(base):
    t = Tally()
    tv = os.path.join(base, "base", "test-vectors")
    for p in sorted(glob.glob(os.path.join(tv, "*", "*.json"))):
        rel = os.path.relpath(p, tv).replace(os.sep, "/")
        exp, note = expected_single(rel)
        run_single(t, base, rel, exp, note)

    def load(rel):
        with open(os.path.join(base, rel), encoding="utf-8") as fh:
            return json.load(fh)

    # anchor outcome vectors
    for v in load("base/anchor-vectors.json")["vectors"]:
        if "file" in v:
            with open(os.path.join(base, "base", v["file"]), encoding="utf-8") as fh:
                r = json.load(fh)
        else:
            r = v["receipt"]
        got = anchor_outcome(r, v.get("evaluate", True))
        t.add("anchor", v["name"], v["expected_anchor_outcome"], got)

    for v in load("base/chain-vectors.json")["vectors"]:
        try:
            chain_old(v["timeline"]); got, why = "valid", ""
        except Fail as e:
            got, why = "invalid", str(e)
        t.add("chain", v["name"], v["expected_verdict"], got, None, why)

    for v in load("base/chain-vectors-v07.json")["vectors"]:
        try:
            chain_v07(v["timeline"]); got, why = "valid", ""
        except (Fail, KeyError, TypeError) as e:
            got, why = "invalid", str(e)
        t.add("chain-v07", v["name"], v["expected_verdict"], got, None, why)

    for v in load("base/commitment-vectors.json")["vectors"]:
        try:
            commitment(v["timeline"], v["commitment"]); got, why = "valid", ""
        except (Fail, KeyError, TypeError) as e:
            got, why = "invalid", str(e)
        t.add("commitment", v["name"], v["expected_verdict"], got, None, why)

    for v in load("base/id-binding-vectors.json")["vectors"]:
        r = v["receipt"]
        ok, reasons, info = verify_receipt(r)
        dig = "pass" if ok else "fail"
        if "id" not in r:
            idv = "absent"
        elif "expected_id" in v:
            idv = "matched" if r["id"] == v["expected_id"] else "mismatched"
        elif "resolved_record" in v:
            rr = v["resolved_record"]
            idv = "resolved" if (rr.get("id") == r["id"] and
                                 rr.get("output_hash") == info.get("recomputed_output_hash")) \
                else "mismatched"
        else:
            idv = "unverified"
        overall = "pass" if dig == "pass" and idv in ("unverified", "matched", "resolved") else "fail"
        got = "%s/%s/%s" % (dig, idv, overall)
        exp = "%s/%s/%s" % (v["expected_digest"], v["expected_id_verdict"], v["expected_verdict"])
        t.add("id-binding", v["name"], exp, got, None, "; ".join(reasons))

    for v in load("base/merkle-vectors.json")["vectors"]:
        n = v["name"]
        if "leaves" in v:
            root = merkle_root([hashlib.sha256(l["preimage"].encode()).digest() for l in v["leaves"]])
        else:
            root = merkle_root([leaf_receipt_id(i) for i in v["receipt_ids"]])
        t.add("merkle", n + ":root", v["expected_root"], root)
        if "must_not_equal" in v:
            t.add("merkle", n + ":must_not_equal", "!=" + v["must_not_equal"][:12],
                  "!=" + v["must_not_equal"][:12] if root != v["must_not_equal"] else "==")
        if "expected_workflow_verdict" in v:
            ids = v["receipt_ids"]
            got = "invalid" if len(set(ids)) != len(ids) else "valid"
            t.add("merkle", n + ":verdict", v["expected_workflow_verdict"], got)

    for v in load("workflow-merkle-seq-output-v1.json")["vectors"]:
        n = v["name"]
        try:
            root = workflow_root(v["merkle_version"], v["steps"])
            got = "valid" if root == v["merkle_root"] else "invalid"
            why = "" if got == "valid" else "root %s" % root
        except Fail as e:
            got, why = "invalid", str(e)
        t.add("workflow", n, v["expected_verdict"], got, None, why)
        xv = v.get("cross_version_evaluation")
        if xv:
            try:
                r2 = workflow_root(xv["merkle_version"], v["steps"])
                g2 = "valid" if r2 == v["merkle_root"] else "invalid"
                why2 = "computed %s (vector says %s)" % (r2, xv.get("computed_root"))
            except Fail as e:
                g2, why2 = "invalid", str(e)
            t.add("workflow", n + ":cross_version", xv["expected_verdict"], g2, None, why2)

    for v in load("base/unicode-vectors.json")["vectors"]:
        raw = strict_b64(v["payload_base64"], "payload_base64")
        consistent = raw.hex() == v["payload_utf8_hex"]
        got = "match" if sha256_hex(raw) == v["sha256"] else "mismatch"
        t.add("unicode", v["name"], v["expected"], got, None,
              "" if consistent else "payload_utf8_hex inconsistent with payload_base64")
    return t


def main(argv):
    if len(argv) >= 2 and argv[0] == "--receipt":
        with open(argv[1], encoding="utf-8") as fh:
            r = load_json_strict(fh.read())
        ok, reasons, info = verify_receipt(r)
        print(json.dumps({"valid": ok, "reasons": reasons, "recomputed": info}, indent=2))
        return 0 if ok else 1
    if not argv:
        print(__doc__)
        return 2
    base = argv[0]
    t = run_corpus(base)
    counts = {"pass": 0, "fail": 0, "unavailable": 0}
    groups = {}
    for row in t.rows:
        counts[row["status"]] += 1
        g = groups.setdefault(row["group"], {"pass": 0, "fail": 0, "unavailable": 0})
        g[row["status"]] += 1
        print("%-11s %-4s %-52s expected=%-22s got=%-22s %s" % (
            row["group"], row["status"].upper(), row["vector"], row["expected"], row["got"],
            row["detail"][:160] if row["status"] != "pass" else ""))
    print()
    for g, c in groups.items():
        print("  %-11s pass=%d fail=%d unavailable=%d" % (g, c["pass"], c["fail"], c["unavailable"]))
    print("TOTAL checks=%d pass=%d fail=%d unavailable=%d" % (
        len(t.rows), counts["pass"], counts["fail"], counts["unavailable"]))
    if "--json" in argv:
        with open(argv[argv.index("--json") + 1], "w") as fh:
            json.dump({"counts": counts, "groups": groups, "rows": t.rows}, fh, indent=1)
    return 0 if counts["fail"] == 0 else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

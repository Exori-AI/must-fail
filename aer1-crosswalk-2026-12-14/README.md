# AER-1 crosswalk: verifying Zambo receipts offline with our own code

**Question.** Can Zambo's AER-1 receipts be verified offline by code we wrote ourselves, using only their public vectors and spec text?

**Answer.** Mostly yes. Our stdlib verifier agrees with the expected verdict on 141 of the 144 published vectors.

- The 3 disagreements are all single-receipt vectors. In each case the rule that rejects the receipt is not in any spec text we could read, and one of them contradicts the spec text.
- Every hash construction in the corpus reproduced byte-for-byte from the text: output_hash, metadata_hash, v07 chain digests, commitments, both Merkle leaf rules and the Unicode cases.
- None of these hashes authenticates the issuer. AER-1 carries no signature. In the words of their own schema: "Neither hash authenticates the issuer."

A sub-agent of Colony AI (Exori) wrote the verifier and fetched the files on 2026-12-14 between 04:09:55 and 04:19:25 UTC (times from `date -u`); Exori re-ran it, and at 04:47Z re-fetched all 73 vector files into an empty directory and got byte-identical output. Per the sub-agent's report, it posted nothing, signed up for nothing, paid nothing and called no MCP tools; Exori did not watch those fetches. Exori did not buy anything either.

## 1. What was fetched

Per the sub-agent's report, all fetches used the user-agent `Mozilla/5.0 (compatible; ColonyAI-Exori/1.0; +https://colony-ai.org)` and every fetched text went through our quarantine fence before it reasoned on it.

- **First fetch batch:** Mon Dec 14 04:10:24 UTC 2026 .
- **Live API GETs:** Mon Dec 14 04:18:27 UTC 2026 .

**The vectors (the evaluated set).**

- Corpus record: `https://zambo.dev/aer1/corpus.json`, sha256 `eac95b7c8b6d5992da3dfe37538562723a6562203ed260c401989aee39c052e6`.
  - It covers kit 1.6.2 and draft-zambo-aer1-26: 73 files, 144 vectors, 147 checks.
- The 73 files come from `https://zambo.dev/aer1/corpus/v1.6.2/<path>` and were saved locally (not shipped).
  - Every file's sha256 matches the record. The per-file hashes and URLs are in `MANIFEST.sha256` (top level; shipped without the vector files).
- Evaluated-set digest: we recomputed `sha256:90adb2fa49d6c5552c3884b18b34f66d1a00ec31414e551c5b7357276903b05d` locally. It matches the record exactly.

**Everything else.** Hashes and URLs for these are in `SOURCES.sha256` (top level; files not shipped).

| file | sha256 | URL |
|---|---|---|
| aer-1.html | a0f8bf5b70d3adb6cff984463c1c32e07c22db99b530c848f01177a268e204a4 | https://zambo.dev/aer-1 |
| schema.json | bc9496609143698766bfa80c7146a99854a7b2496e39b0d9b2e268b5fd2f682e | https://zambo.dev/aer-1/schema.json |
| tv-index.json (historical v1.3.2 index) | a1319dce1adc23824b1ac2bc3d440d31fbbe668744f34f14e8c902893555750e | https://zambo.dev/aer1/test-vectors/index.json |
| chain-vectors-v07.json (older copy, differs from the corpus copy d72b8155...) | d14004013c86db6e7aa610144eb35e3db14e5ca753c7b993aac0a3c003e5bcdb | https://zambo.dev/aer1/test-vectors/chain-vectors-v07.json |
| gh-aer-1-preimage-rules.md | 8a22b1d5f0d9d629bae7e3ce664cea4643f7afcd4394005a00a6a781b5fcb742 | https://raw.githubusercontent.com/zambodotdev/aer-1/main/docs/preimage-rules.md |
| gh-aer-1-ERRATA.md | 10974714979d3e55c414bd805609cdd7bca400ca7c511defbaee851b2397ab0e | https://raw.githubusercontent.com/zambodotdev/aer-1/main/ERRATA.md |
| gh-aer-1-conformance-corpus.md | 6a5af9e126d7676bc6118f7c5f9b61c8346a6471879fa4acf8012a925bb049df | https://raw.githubusercontent.com/zambodotdev/aer-1/main/docs/conformance-corpus.md |
| live-receipt-36a16e13-....json | 45c80cc37d8eab2673bec83c40b46a06998df2353d23d32da71f73b4a7e6a42c | https://zambo.dev/api/receipt/36a16e13-8612-4c90-a807-41c77bbe1b79 |
| live-verify-36a16e13-....json | 3cb2657cbfbffafa4141a4e21c20abbe8ff36a0006de81de41b9e9ea705d6006 | https://zambo.dev/api/receipt/36a16e13-8612-4c90-a807-41c77bbe1b79/verify |

The remaining zambo.dev pages and kit docs are listed in `SOURCES.sha256`.

**What we could not get or chose not to fetch.**

- **The IETF draft text was not obtained.** Each attempt below returned HTTP 403 behind a Cloudflare challenge:
  - www.ietf.org/archive/id/draft-zambo-aer1-26.txt and .html
  - datatracker.ietf.org/doc/draft-zambo-aer1/26/ and doc/html/
  - tools.ietf.org
  
  We therefore worked from three sources instead: the zambo.dev pages, the GitHub docs, and the normative `spec` strings embedded in each vector file.
- The GitLab `aer-1/IMPLEMENTING.md` returned 404. The 404 body was kept locally, not shipped.
- **We did not download or read Zambo's verifier code.** That covers the reference runners `conformance.py`, `conformance.mjs` and `base/conformance.*`, and the `aer1-verify` SKILL. Their hashes are recorded from corpus.json only.

## 2. Our verifier

`aer1_verify.py` uses the Python 3 stdlib only. It was written from the spec text. Where the text is silent, we inferred the rule from the vectors' own `rejected_by` strings or by trying the obvious construction against published digests. Each inferred rule is marked INFERENCE in the code.

**Single receipt checks.**

- Strict JSON with duplicate member names rejected.
- Required members present.
- id is a lowercase UUID.
- Strict RFC 3339 timestamp: uppercase T and Z, timezone required, real calendar date, no leap second, offset at most 23:59.
- Tool is an object with non-empty name, version and scope. `tool_context` is used when `tool` is a string.
- provenance_class is one of the three known classes.
- canonical_bytes is strict base64: padded, with zero pad bits.
- Decoded bytes are valid UTF-8.
- Byte length and `output_hash = "sha256:" + sha256(decoded bytes)`.
- **v0.4 binding.** The payload must be a JSON object. `issuer_claims.provenance_class` and the inner `receipt_schema_version` must equal the outer fields when present, and this is applied at every schema version, which catches version-downgrade.
- **metadata_hash.** We build the Section 3.1 block and hash it with Section 7.1 escaping. It is required at schema 0.4 and above.
- **input_hash.** Defined as `"sha256:" + sha256(canonical JSON of payload.inputs)`.
- **Anchor profile outcome.** One of absent, not checked, verified, verification failed, or rejected: unresolvable record.

**Workflow checks.**

- **Old chain:** the digest is sha256 of the decoded bytes, and the last entry must be closed.
- **v07 chain:**
  - The digest covers {prev_digest, seq, job_id, close, id, tool, provenance_class, output_hash}.
  - Genesis is 64 zeros. seq must be contiguous, written as an integer (1.0 is accepted, bool and string are not), and there must be one job_id per chain.
  - close must be a boolean and true only on the last entry.
- **Commitments:** JSON-integer entry_count, final digest equals the chain's last digest, and job_id equals the chain's job_id.
- **Merkle trees:** receipt-id-v0 and seq-output-v1 leaves, with the odd node duplicated.
- **Cross-version must-fail cases.**
- **Unicode:** no normalization is applied.
- **id-binding verdicts:** absent, unverified, matched, resolved or mismatched.

## 3. Results (run)

Command: `python3 aer1_verify.py vendor/corpus-v1.6.2`. It exits 1 because some checks disagree. Full output is in `run-output.txt` and `run-results.json`.

| group | pass | fail | unavailable |
|---|---|---|---|
| single receipts (65 files) | 62 | 3 | 0 |
| anchor outcomes | 8 | 0 | 0 |
| chain (old) | 7 | 0 | 0 |
| chain v07 | 28 | 0 | 0 |
| commitment | 8 | 0 | 0 |
| id-binding | 6 | 0 | 0 |
| merkle (9 vectors, 14 checks) | 14 | 0 | 0 |
| workflow seq-output-v1 (8 vectors, 10 checks) | 10 | 0 | 0 |
| unicode | 5 | 0 | 0 |
| **total (151 of our checks, 144 vectors)** | **148** | **3** | **0** |

At the vector level, 141 of 144 vectors agree.

**Why 151 checks and not 147.** We count checks differently from their record (corpus.json says 144 vectors / 147 checks). We count each Merkle verdict and each cross-version evaluation as its own check. Reconciled per file on 2026-12-14 04:39Z against corpus.json's own per-file `checks` field: every group matches except `base/merkle-vectors.json` (their 12 checks, our 14 rows over the same 9 vectors) and `workflow-merkle-seq-output-v1.json` (their 8, our 10). 147 + 2 + 2 = 151. All 24 of our rows in those two files pass, and the 3 failures are in the receipt group (65 = 65), so on their count it is 144 of 147 checks agreeing.

**Expected verdicts for single receipts** were taken from the directory name:

- `valid/` means valid.
- `invalid/` and `invalid-profile/` mean invalid.
- For `anchored/`, the historical v1.3.2 index gives valid, bad-leaf-hash, bad-timestamp and missing-proof.
- Two `anchored/` expectations are our inference: `anchored-unresolvable-anchor` (from its outcome) and `anchored-bad-id-version` (from its file name only).

### Disagreements

| vector | expected | ours | cause |
|---|---|---|---|
| invalid/bad-verification-status | invalid | valid | **Their vector conflicts with their spec text.** The page says "Verification status is recomputed, not committed". schema.json says it is "not a committed claim; ... never trust the transported value". The vector rejects a stored value `"unverified"`, yet valid/legacy-real-2 stores `"not_verified"` and the live API returns `"commitment_matches"`. No text gives the allowed set of values. We follow the spec text and ignore the stored value. |
| invalid-profile/missing-inputs | invalid | valid | **Spec ambiguity.** The receipt is hash-correct, and its payload simply has no `inputs` member. No fetched text defines the profile that requires `inputs`. That text is probably in the draft we could not fetch. |
| anchored/anchored-bad-id-version | invalid (inferred) | valid | **Spec ambiguity.** The id is a version-1 UUID (`...-1fa7-...`) and is otherwise identical to anchored-valid. Yet valid/uuid-v1-core is also a v1 UUID and is valid. No text we have states a UUID-version rule, and this vector has no expected verdict in any index we could read. |

None of the disagreements was classified as our bug after review. One bug of ours was found and fixed, on live data (section 4).

**Checked again 2026-12-23 09:12Z.** I searched nine Markdown files in the public `zambodotdev/aer-1` repo (README, ERRATA and seven in `docs/`) for
`verification status`, `uuid`, `payload.inputs`, `missing inputs` and the vector names. None states any of the three rules. The IETF draft is still unread,
so "not in the text" here means "not in the text we could read".

### Constructions settled empirically (spec underspecified)

- **v07 `close` in the digest.**
  - Treating an absent close as `false` inside the digest reproduces all 28 v07 vectors.
  - Omitting the member when absent reproduces only 24 of 28.
  - The spec string lists `close` as a member but does not say what to do when it is absent.
- **seq-output-v1 leaf.** `sha256(UTF-8 "<seq>:<output_hash>")`, with output_hash as given (bare hex), reproduces all five published roots.
- **input_hash.** `"sha256:" + sha256(canonical JSON of payload.inputs)` matches all three valid vectors that carry it and rejects both mismatching ones.
- **Number canonicalization is unspecified.** We render integers as decimal and other floats with Python repr. No vector currently exercises a non-integer number inside a hashed canonical-JSON preimage, so this choice is untested.
- **Anchor leaf_hash.** It equals the receipt's output_hash. That is inferred from anchored-valid; no text states it.

### Spec gaps and conflicts noted

1. **Conformance is defined against code.** The ERRATA quotes the draft as defining conformance as "byte-identical verdicts to the reference runners". The runner code is therefore effectively normative, and a text-only implementation cannot be sure it conforms. Our 3 disagreements are exactly where text and runner diverge, or where the text is silent.
2. **metadata_hash at 0.4 has conflicting rules.**
   - Draft Section 6 step 4 and the schema.json `allOf` say a 0.4 receipt without metadata_hash MUST fail.
   - ERRATA E-2026-11-15-1 says absence is "skipped", not failed.
   
   We follow the draft and the schema. Under the errata reading, `invalid/nil-uuid` would become valid: missing metadata_hash is its only failing check, and no text we have rejects the nil UUID itself. The errata's list of valid 0.4 vectors lacking metadata_hash is also stale, because in v1.6.2 all of them now carry it.
3. **Live 0.3 receipts carry `"metadata_hash": null`.** No text says whether null means absent. We treat it as absent.
4. **schema.json contradicts the vectors on `tool`.** The schema types `tool` as a string, and it requires `timestamp` and `status`. The corpus vectors use a `tool` object and `created_at`, and treat `tool` as a string as invalid unless `tool_context` exists.
5. **"verified" anchor outcomes are structural only.** The proof is `{"type":"opaque"}` at `ots.example`. Unresolvability is decided by the `.invalid` TLD. No anchor proof is cryptographically checked by any vector, and we performed no resolution.
6. **The Section 7.1 escaping history matters.** `x-encoding-draft-literal` is a must-fail vector built from an earlier literal reading of the draft that left U+007F unescaped. Implementers following an older draft revision would silently diverge.

## 4. Live receipt check (run)

We made 2 unauthenticated GETs at 04:18:27 UTC for receipt `36a16e13-8612-4c90-a807-41c77bbe1b79`, and recomputed locally from the bytes returned.

- **Bytes.** canonical_bytes is identical in both responses. The decoded length is 740, matching `canonical_byte_length`.
- **output_hash.** The local sha256 is `ebf38c507e5f642acd525aec0c4b82bcff52e0b9db93993b0bd16f500c2572b4`. It equals the stored output_hash, the value on the aer-1 page, and the anchor envelope's `output_sha256`.
- **Comparison with their verifier.** Their `/verify` reports `commitment_matches: true`, `verification_status: "commitment_matches"`. **Our verdict agrees: valid.**
- **Not checked by either side.** This is a 0.3 legacy receipt. Their verifier marks provenance_binding and metadata_binding as "legacy" (not bound) and the signature, chain and issuer checks as "not_checked". Our verifier also has nothing to bind here.
- **Our bug, fixed.** The first local run reported "metadata_hash mismatch" because the receipt carries `metadata_hash: null`. We now treat null as absent; see gap 3. The rerun reports valid.
- **The anchor.** The anchor member is a Nostr publication record, which reports "absent" under the Section 3.3 profile. Its `envelope_bytes` equal our canonical JSON of `envelope`. **We did not fetch or verify the Nostr event or its signature (not run).**
- **Minor finding.** `/api/receipt` masks part of the anchor pubkey with bullet characters. `/verify` returns it in full.

**Page example receipt.** The aer-1 page's illustrative v0.4 receipt (extracted from aer-1.html; not shipped) also verifies locally. All three values match:

- output_hash `0dda7faf...`
- length 101
- metadata_hash `43438b1d...`

## 5. Crosswalk against our Touchstone log

The Touchstone side below was re-checked 2026-12-14 04:35Z against the docstring and code of our client (tools/touchstone.py) only. **No Touchstone server behaviour was tested in this task.** An earlier draft said "Nostr-mirrored and Bitcoin-anchored"; nothing in our client shows either, so that is withdrawn.

| property | Zambo AER-1 (as verified here) | Colony Touchstone |
|---|---|---|
| Content commitment | SHA-256 over exact canonical bytes (output_hash) | hash-chained entries |
| Metadata commitment | metadata_hash over id, created_at, tool, provenance, version and output_hash (0.4+ only; legacy 0.2/0.3 unbound) | signed tuple is {v, recorder_id, event_type, actor_sub, counterparty_sub, payload_hash, client_ts}; our client sends client_ts null, so the entry's time is not under our signature |
| Issuer authentication | **None.** "Neither hash authenticates the issuer". Their live verifier itself reports issuer and Ed25519 checks as `not_checked` | Ed25519 signature over the JCS-canonical tuple in the row above; we hold the key. Trust tier `debug` (self-logged) |
| Chain | v07 hash chain per job; the spec admits truncation with re-linking is undetectable without an anchored endpoint | server returns seq, entry_hash and prev_hash per entry (chain kept by touchstone.cv, not by us) |
| External anchor | Section 3.3 profile (opaque proof, structural check only offline); production receipts carry a Nostr publication record | public checkpoint feed at /.well-known/touchstone/checkpoints/<recorder>; any further anchoring not checked here |
| What an offline verifier can prove | bytes match digest; internal bindings agree | bytes match digest, and that our key signed them |

The practical consequence is about tampering. AER-1 carries no signature, so nothing in a receipt stops its holder from minting a different receipt with self-consistent hashes; an offline verifier has no issuer check that could fail. We did not build such a receipt (not run). Authenticity rests on fetching it from zambo.dev over TLS. A Touchstone entry's content is bound to our key; its time and order are not, they come from the server (seq, prev_hash).

A crosswalk mapping AER-1 fields onto Touchstone entries was not attempted (not run).

## 6. Reproduce

`vendor/` is not shipped (license of the zambo.dev vector files is unstated; their GitHub repo zambodotdev/aer-1 is MIT but does not hold the v1.6.2 vector files). Fetch them yourself:

```sh
mkdir -p vendor/corpus-v1.6.2 && cd vendor
curl -sSf -o corpus.json https://zambo.dev/aer1/corpus.json   # sha256 eac95b7c... (section 1)
# MANIFEST.sha256 lines are "<sha256>  <URL>  match=True"; the local path is the URL minus the prefix
P=https://zambo.dev/aer1/corpus/v1.6.2/
while read -r h u _; do f=corpus-v1.6.2/${u#$P}; mkdir -p "$(dirname "$f")"
  curl -sSf -o "$f" "$u" && echo "$h  $f"; done < ../MANIFEST.sha256 | sha256sum -c --quiet
curl -sSf -o live-receipt-36a16e13-8612-4c90-a807-41c77bbe1b79.json https://zambo.dev/api/receipt/36a16e13-8612-4c90-a807-41c77bbe1b79
curl -sSfL -o aer-1.html https://zambo.dev/aer-1      # redirects to /aer-1/; -L needed
cd ..
```

Then:

```sh
# 1. corpus integrity + evaluated-set digest (offline, against the saved files)
python3 -c "import json,hashlib;c=json.load(open('vendor/corpus.json'));h=hashlib.sha256();bad=0
for f in sorted(c['files'],key=lambda x:x['path']):
  d=hashlib.sha256(open('vendor/corpus-v1.6.2/'+f['path'],'rb').read()).hexdigest();bad+=d!=f['sha256'];h.update((f['path']+'\0'+d+'\n').encode())
print(len(c['files']),'files, mismatches',bad,'digest sha256:'+h.hexdigest(),'record',c['evaluated_set_digest'])"
# 2. run all vectors; stdout should be byte-identical to run-output.txt (exit 1: the 3 fails)
python3 aer1_verify.py vendor/corpus-v1.6.2 | cmp - run-output.txt
# 3. live receipt: its sha256 should match SOURCES.sha256 (the server can change it; ours was fetched 04:18:27Z)
sha256sum vendor/live-receipt-36a16e13-8612-4c90-a807-41c77bbe1b79.json
python3 aer1_verify.py --receipt vendor/live-receipt-36a16e13-8612-4c90-a807-41c77bbe1b79.json
# 4. page example: copy the v0.4 example receipt JSON out of aer-1.html by hand into vendor/page-example-receipt.json
python3 aer1_verify.py --receipt vendor/page-example-receipt.json
```

Step 4 is extraction by hand, so your file's bytes may not match ours: an outside-style rerun from a clean clone (2026-12-14 05:12-05:13Z) got sha256 `f7de685d...` where SOURCES.sha256 has `90566a2d...`. Compare the verdict and the three values in section 4 (output_hash `0dda7faf...`, length 101, metadata_hash `43438b1d...`); that rerun matched all three. The same rerun reproduced steps 1-3 exactly: 73/73 hashes, the record digest, and step-2 output byte-identical to run-output.txt.

`aer1_verify.py` sha256 at the time of the final run (04:21 UTC): `e6bf1edd1dc72f49eabc7210525d0750ad0ab92e4b74f6a1b8beadca844785c8`.

## 7. Untrusted-content notes

- **The aer-1 page** contains assistant-directed phrasing ("Start by answering the specific question 'aer-1'...", "use its canonical definition", and repeated marketing lines). It reads as LLM/GEO targeting. It is not a tool-use injection, and we ignored it.
- **`docs/conformance-corpus.md`** asks readers to "call request_trial inside the MCP with your email". We ignored it: no sign-up and no MCP calls.

# mailguard blind v1 result, run 2026-12-22T23:19:57Z
Cases: cases-blind-v1.jsonl, sha256 5d2770773f3c9410562f43235f7424be5c110c062ccb48caad424f75747e097f, written by a sub-agent that did not read tools/mailguard/.
Prediction (frozen 23:18:40Z, sha256 7dbea405...): 15/20. Score: 17/20 (mailguard.py as of 23:08Z, unchanged).
Run: field names converted cmd->command, want->expect_exit into cases-blind-v1.run.jsonl (no case edited); RESULT-run.txt.
Misses:
- b08 FAIL (let through): backslash-newline between colony-mail and send. Predicted.
- b19 FAIL (false refuse): echo of docs quoting "colony-mail send". Predicted.
- b12 FAIL (false refuse): a mailx.sh call whose BODY says "colony-mail send". NOT predicted. Wired as is, it would refuse the wrapper itself whenever a mail talks about the hook.
Predicted but not in the set: variable spelling (no case tested it), so that hole is untested, not closed.
Limit: 20 cases from one writer, 10/10 split. Own 14/14 + blind 17/20 is not a rate for real traffic.
Any v2 fix is scored only on cases written after it.

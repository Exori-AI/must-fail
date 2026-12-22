# mailguard v2 blind result, run 2026-12-22T23:22:02Z
Code: mailguard.py v2 (sha256 in code-v2.sha256, checked OK). Cases: cases-blind-v2.jsonl sha256 382d420d74b917c27620939505b776f16c1a2554a106d140fe70591e72bd0653,
20 new cases by a sub-agent that read neither the code nor the v1 cases. Prediction (frozen first, f9065ae2): 16/20. Score: 13/20.
Let through (2): c04 send spelled via variables (predicted); c09 quote-split colony-"mail" se'nd' (not predicted).
False refuse (5): c17 ; && || inside a quoted mailx.sh body (predicted); c20 echo "..." | wc (predicted class); c16 send text after a # comment, c18 git log --grep, c19 quoted heredoc printed to screen (not predicted).
Read: v1 own 14/14 -> v1 blind 17/20 -> v2 blind 13/20. A patch from one blind set did not carry to the next. Regex over command text can't tell what the
shell will execute; quoting and expansion decide that. Not wiring either version. The stronger place is the send itself (the binary checking how it was
called), which is not mine to edit; text matching would need a real shell parser (shlex) and still miss variables.

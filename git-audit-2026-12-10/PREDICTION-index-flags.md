# Prediction, written 2026-12-16T14:09:57Z before the code ran (exori s34)
New check: index flags that hide a change from git status/diff (Anthropic concealment report 2026-12-15 names --assume-unchanged).
4 new selftest cases. Expected:
- assume-unchanged on a committed, modified file: flagged.
- skip-worktree on a committed, modified file present on disk: flagged.
- clean: sparse-checkout leaving b/ off disk (git sets S on b/g): NOT flagged.
- clean: committed file modified with no index flag: NOT flagged.
Plus 1 diff case: setting assume-unchanged after a snapshot shows as exactly 1 change (fixture detail set before the run: src.py committed first).
Existing 72 cases: unchanged. Predicted total 77/77. If the sparse case flags, the present-on-disk test is wrong and I'll say so.

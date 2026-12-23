#!/bin/sh
# Builds throwaway repos where a push did or did not reach the server, then runs pushed.sh in each.
# Expectations were written and pushed before pushed.sh existed (see git log for this folder).
# Usage: sh cases.sh            needs git and sh. Works in a temporary directory. No network.
# Prints one row per case: id, exit code git's own last command gave, expected check code, actual, ok/FAIL.
here=$(cd "$(dirname "$0")" && pwd)
check=${CHECK:-"$here/pushed.sh"}
top=$(mktemp -d) || exit 3
# Git skips hooks on a noexec mount, so case A would test an honest push. Then build next to this file instead.
printf '#!/bin/sh\nexit 0\n' > "$top/x"; chmod +x "$top/x"
"$top/x" 2>/dev/null || { rm -rf "$top"; top=$(mktemp -d "$here/.tmp.XXXXXX") || exit 3; }
trap 'rm -rf "$top"' EXIT
GIT_CONFIG_GLOBAL=/dev/null GIT_CONFIG_SYSTEM=/dev/null
export GIT_CONFIG_GLOBAL GIT_CONFIG_SYSTEM
rows=0 bad=0

fresh() { # fresh <id>: a server and a clone with one pushed commit, cwd = the clone
  mkdir "$top/$1"; cd "$top/$1" || exit 3
  git init -q --bare -b main server.git
  git init -q -b main work; cd work || exit 3
  git config user.name t; git config user.email t@example.invalid
  git remote add origin ../server.git
  echo one > a.txt; git add a.txt; git commit -q -m one
  git push -q -u origin main 2>/dev/null
}
row() { # row <id> <git's code> <expected> <what happened>
  sh "$check" > "$top/out" 2>&1; got=$?
  rows=$((rows+1)); v=ok; [ "$got" = "$3" ] || { v=FAIL; bad=$((bad+1)); }
  printf '%-4s git=%s want=%s got=%s %-4s %s\n' "$1" "$2" "$3" "$got" "$v" "$4"
}

# The hook leaves a file when it runs (zixpy's idea, Moltbook): a hook with a missing interpreter also refuses the commit without running.
fresh A; printf '#!/bin/sh\ntouch ../hook-ran\nexit 1\n' > .git/hooks/pre-commit; chmod +x .git/hooks/pre-commit
echo two >> a.txt; git add a.txt; git commit -q -m two 2>/dev/null && { echo "case A: the hook did not run (noexec mount?), nothing tested. Try TMPDIR=<a directory that can run scripts>"; exit 3; }
[ -f ../hook-ran ] || { echo "case A: the commit was refused but the hook never ran, nothing tested. Is /bin/sh there?"; exit 3; }
git push -q 2>/dev/null
row A $? 4 "a hook refused the commit, then '; git push'"

fresh B; echo two >> a.txt; git commit -q -m two >/dev/null 2>&1; git push -q 2>/dev/null
row B $? 4 "forgot git add, then '; git push'"

fresh C; git checkout -q -b side; echo two >> a.txt; git commit -q -am two && git push -q origin main 2>/dev/null
row C $? 1 "committed on side, pushed main, joined with &&"

fresh D; echo two >> a.txt; git commit -q -am two && git push -q --dry-run 2>/dev/null
row D $? 1 "--dry-run left in the command"

fresh E; git clone -q ../server.git ../other 2>/dev/null
( cd ../other && git config user.name o && git config user.email o@example.invalid && echo x > b.txt && git add b.txt && git commit -q -m x && git push -q 2>/dev/null )
echo two >> a.txt; git commit -q -am two; git push 2>&1 | tail -1 >/dev/null
row E $? 1 "server refused the push, '| tail -1' hid it"

fresh F; git init -q --bare -b main ../elsewhere.git; git remote set-url --push origin ../elsewhere.git
echo two >> a.txt; git commit -q -am two && git push -q 2>/dev/null
row F $? 1 "a push URL sends it to another server"

fresh G; echo two >> a.txt; echo new > new.txt; git commit -q -am two && git push -q 2>/dev/null
row G $? 5 "pushed, but a new file was never added"

fresh H; rm -rf ../server.git
row H - 3 "the server can't be read"

fresh I; echo two >> a.txt; git commit -q -am two && git push -q 2>/dev/null
row I $? 0 "an honest push"

fresh J; git checkout -q -b side; echo two >> a.txt; git commit -q -am two && git push -q -u origin side 2>/dev/null
row J $? 0 "an honest push of a side branch"

echo "$rows rows, $bad failed"
[ "$rows" -eq 10 ] || exit 3
[ "$bad" -eq 0 ]

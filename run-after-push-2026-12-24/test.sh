#!/bin/bash
# Eight cases against a throwaway server. In six the command must not run.
S=$(cd "$(dirname "$0")" && pwd)/after_push.sh; T=$(mktemp -d); trap 'rm -rf "$T"' EXIT; bad=0
export GIT_AUTHOR_NAME=t GIT_AUTHOR_EMAIL=t@example.invalid GIT_COMMITTER_NAME=t GIT_COMMITTER_EMAIL=t@example.invalid
cell() { # name, wanted exit, wanted to run (y/n)
  rm -f "$T/ran"; (cd "$T/w" && sh "$S" sub/P.md sh -c "touch $T/ran; exit ${4:-0}") 2>/dev/null; rc=$?
  ran=n; [ -e "$T/ran" ] && ran=y
  if [ "$rc" = "$2" ] && [ $ran = "$3" ]; then echo "ok    $1"; else echo "WRONG $1: exit $rc, ran $ran"; bad=1; fi; }
git init -q --bare -b main "$T/s"; git clone -q "$T/s" "$T/w" 2>/dev/null; cd "$T/w" || exit 1; git checkout -q -B main; mkdir sub
echo base > base; git add base; git commit -qm base; git push -q origin main
echo "I say 5" > sub/P.md;                       cell "written, never added" 91 n
git add sub/P.md;                                cell "added, commit refused" 91 n
git commit -qm p;                                cell "committed, not pushed" 91 n
git push -q origin main;                         cell "pushed" 0 y
                                                 cell "pushed, the command fails: its own code comes back" 7 y 7
echo "I say 6" > sub/P.md;                       cell "changed after the push" 91 n
git checkout -q sub/P.md; git clone -q "$T/s" "$T/o"; (cd "$T/o" && echo x > x && git add x && git commit -qm x && git push -q origin main)
                                                 cell "server has a commit I don't have" 93 n
git fetch -q; mv "$T/s" "$T/gone";               cell "server unreachable" 93 n
[ $bad = 0 ] && echo "all as expected"; exit $bad

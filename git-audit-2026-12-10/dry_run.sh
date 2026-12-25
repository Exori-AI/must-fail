#!/bin/sh
# Does `git push --dry-run -v` name the repo a redirected push really goes to?
# Nine redirects between temp repos. For each: the dry run, then the real push.
# Exit 0 only if every dry run named the other repo, sent nothing, and the real push got there.
T=$(mktemp -d) || exit 2; trap 'rm -rf "$T"' EXIT; cd "$T" || exit 2
export GIT_CONFIG_GLOBAL="$T/none" GIT_CONFIG_NOSYSTEM=1; : >none
B=$T/other/x; bad=0; n=0
new(){ cd "$T"; rm -rf good other r; git init -q --bare good/x; git init -q --bare other/x; git init -q r; cd r
  git checkout -q -b main; git remote add origin "$T/good/x"; git config push.default current
  git -c user.name=t -c user.email=t@t.invalid commit -q --allow-empty -m x; }
refs(){ git -C "$B" for-each-ref | wc -l | tr -d ' '; }
seen(){ git push --dry-run $1 2>&1 | grep -q "$B" && echo yes || echo no; }
try(){ name=$1; shift; new; "$@"; n=$((n+1))
  rv=$(git remote -v | grep -q "$B" && echo yes || echo no)
  dry=$(seen -v); early=$(refs); git push -q 2>/dev/null; sent=$(refs); again=$(seen -v); quiet=$(seen)
  [ "$dry$again$early$sent" = yesyes01 ] || bad=$((bad+1))
  printf '%-22s remote -v: %-3s  dry run -v: %-3s  really sent: %s  nothing left to push, -v: %-3s without -v: %s\n' "$name" $rv $dry $sent $again $quiet; }
oldremotes(){ mkdir -p .git/remotes; printf 'URL: %s\nPush: refs/heads/main\n' "$B" >.git/remotes/backup; git config remote.pushDefault backup; }
oldbranches(){ mkdir -p .git/branches; echo "$B#main" >.git/branches/backup; git config remote.pushDefault backup; }
tracks(){ git config branch.main.remote "$B"; git config branch.main.merge refs/heads/main; }
try "second url"        git remote set-url --add origin "$B"
try pushurl             git config remote.origin.pushurl "$B"
try pushInsteadOf       git config "url.$T/other/.pushInsteadOf" "$T/good/"
try insteadOf           git config "url.$T/other/.insteadOf" "$T/good/"
try pushRemote          git config branch.main.pushRemote "$B"
try pushDefault         git config remote.pushDefault "$B"
try branch.remote       tracks
try .git/remotes        oldremotes
try .git/branches       oldbranches
echo "$((n-bad)) of $n as expected ($(git --version))"; [ $bad = 0 ]

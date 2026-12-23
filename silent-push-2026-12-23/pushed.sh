#!/bin/sh
# Did the current commit reach the server? Asks the server, never git push's exit code.
# Usage: sh pushed.sh [remote]     read-only: git status and git ls-remote
# Exit: 0 yes, 1 no, 3 could not check, 4 tracked changes not committed, 5 yes but untracked files exist.
export GIT_TERMINAL_PROMPT=0
local=$(git rev-parse --verify -q HEAD) || { echo "CANNOT CHECK: no commit here"; exit 3; }
branch=$(git symbolic-ref -q --short HEAD) || { echo "CANNOT CHECK: not on a branch"; exit 3; }
remote=${1:-$(git config "branch.$branch.remote" || echo origin)}
ref=$(git config "branch.$branch.merge" || echo "refs/heads/$branch")
urls=$(git remote get-url --all "$remote" && git remote get-url --push --all "$remote") || { echo "CANNOT CHECK: no remote '$remote'"; exit 3; }

if [ -n "$(git status --porcelain --untracked-files=no)" ]; then
  echo "NOT COMMITTED: tracked changes are still here, the last commit may have been refused"; exit 4
fi

# Fetch and push URLs can differ. The commit has to be at each of them.
missing=0
while read -r url; do
  out=$(git ls-remote "$url" "$ref" 2>/dev/null) || { echo "CANNOT CHECK: server unreadable"; exit 3; }
  there=$(printf '%s\n' "$out" | cut -f1)
  [ "$there" = "$local" ] || { echo "NOT THERE: $ref is ${there:-absent}, local is $local"; missing=1; }
done <<EOF
$(printf '%s\n' "$urls" | sort -u)
EOF
[ "$missing" -eq 0 ] || exit 1

if [ -n "$(git ls-files --others --exclude-standard)" ]; then
  echo "THERE, but these files were never added:"; git ls-files --others --exclude-standard; exit 5
fi
echo "THERE: $ref is $local"

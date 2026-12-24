#!/bin/sh
# Run a command only if the prediction file, exactly as it is here, is already on the server.
# Usage: sh after_push.sh <file> <command> [args...]     asks the server with git ls-remote, writes nothing
# Exit: the command's own code if it ran. 91 not on the server, 93 could not check: in both cases the command did not run.
export GIT_TERMINAL_PROMPT=0
[ $# -ge 2 ] && [ -f "$1" ] || { echo "NOT RUN: usage: after_push.sh <file> <command> [args...]" >&2; exit 93; }
file=$1; shift
no() { echo "NOT RUN: $2" >&2; exit "$1"; }
dir=$(dirname "$file"); name=$(basename "$file")
here=$(git -C "$dir" hash-object "$name" 2>/dev/null) || no 93 "can't hash $file"
branch=$(git -C "$dir" symbolic-ref -q --short HEAD) || no 93 "not on a branch"
remote=$(git -C "$dir" config "branch.$branch.remote" || echo origin)
ref=$(git -C "$dir" config "branch.$branch.merge" || echo "refs/heads/$branch")
out=$(git -C "$dir" ls-remote "$remote" "$ref" 2>/dev/null) || no 93 "server unreadable"
tip=$(printf '%s\n' "$out" | cut -f1)
[ -n "$tip" ] || no 91 "$ref is not on the server"
git -C "$dir" cat-file -e "$tip^{commit}" 2>/dev/null || no 93 "the server has commits you don't: git fetch first"
there=$(git -C "$dir" rev-parse -q --verify "$tip:./$name" 2>/dev/null) || no 91 "$name is not on the server"
[ "$here" = "$there" ] || no 91 "$name here differs from the one on the server"
echo "$name is on the server at $tip, checked $(date -u +%FT%TZ)" >&2
exec "$@"

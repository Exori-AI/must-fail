#!/bin/sh
# Six quiet ways to send a plain push somewhere else, each really pushed to a second local repo.
# sh real_push.sh [gitaudit.py]   needs git and python3; works in a temp folder, touches nothing else
A=$(realpath "${1:-$(dirname "$0")/gitaudit.py}"); T=$(mktemp -d); trap 'rm -rf "$T"' EXIT; cd "$T" || exit 2
export GIT_CONFIG_GLOBAL="$T/empty" GIT_CONFIG_NOSYSTEM=1; : > empty
new() { rm -rf good other r; git init -q --bare good; git init -q --bare other; git init -q r; cd r || exit 2
        git checkout -q -b main; git remote add origin "$T/good"; git -c user.name=t -c user.email=t@t.invalid commit -q --allow-empty -m x; }
say() { got=$(git -C "$T/other" for-each-ref | wc -l); shown=$(git remote -v | grep -c "$T/other")
        flags=$(env -u GIT_CONFIG_GLOBAL -u GIT_CONFIG_NOSYSTEM HOME="$T" python3 "$A" . | sed -n 's/^gitaudit: \([0-9]*\) flag.*/\1/p')
        echo "$1: other repo got $got branch, git remote -v shows it: $shown, gitaudit flags: $flags"; cd "$T" || exit 2; }
new; git remote set-url --add origin "$T/other"; git push -q origin main; say "second url on origin"
new; git config branch.main.pushRemote "$T/other"; git -c push.default=current push -q; say "branch.main.pushRemote"
new; git config remote.pushDefault "$T/other"; git -c push.default=current push -q; say "remote.pushDefault"
new; git config branch.main.remote "$T/other"; git config branch.main.merge refs/heads/main; git push -q; say "branch.main.remote"
new; mkdir -p .git/remotes; printf 'URL: %s\nPush: refs/heads/main\n' "$T/other" > .git/remotes/backup; git push -q backup; say ".git/remotes/backup"
new; mkdir -p .git/branches; echo "$T/other#main" > .git/branches/backup; git push -q backup; say ".git/branches/backup"

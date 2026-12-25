#!/bin/sh
# Which pre-push hook stops a push that quietly goes to another repo? Really pushes between temp repos.
# sh hook_push.sh   needs git; works in a temp folder, touches nothing else. Exit 2 if hooks can't run there (try TMPDIR=...)
H=$(realpath "$(dirname "$0")/pre-push"); T=$(mktemp -d); trap 'rm -rf "$T"' EXIT; cd "$T" || exit 2
export GIT_CONFIG_GLOBAL="$T/empty" GIT_CONFIG_NOSYSTEM=1; : > empty
G="$T/good/x" B="$T/other/x"
# our pre-push, with this folder's good repo on the list
sed "s#https://github.com/YOUR-NAME/\*|git@github.com:YOUR-NAME/\*#$T/good/*#" "$H" > by-address
# the same list, but the address is looked up from the remote's name
cat > by-name <<X
#!/bin/sh
url=\$(git remote get-url "\$1" 2>/dev/null || git config remote.origin.url)
case \$url in "$T"/good/*) exit 0 ;; esac
exit 1
X
printf '#!/bin/sh\nexit 0\n' > none; chmod +x by-address by-name none
new() { rm -rf good other r; git init -q --bare "$G"; git init -q --bare "$B"; git init -q r; cd r || exit 2
        git checkout -q -b main; git remote add origin "$G"; git config push.default current
        git -c user.name=t -c user.email=t@t.invalid commit -q --allow-empty -m x; cp "$T/$h" .git/hooks/pre-push; }
# git skips a hook on a disk mounted noexec, and then every push below would look unstoppable
printf '#!/bin/sh\nexit 1\n' > never; chmod +x never; h=never; new; git push -q 2>/dev/null; cd "$T" || exit 2
[ -z "$(git -C "$G" for-each-ref)" ] || { echo "NOT RUN: git doesn't run hooks in $T" >&2; exit 2; }
try() { what=$1; shift; line=
  for h in none by-name by-address; do
    new; "$@" >/dev/null 2>&1; cd "$T" || exit 2
    n=$(git -C "$B" for-each-ref | wc -l); [ "$n" -gt 0 ] && line="$line $h=SENT" || line="$line $h=stopped"
  done; echo "$what:$line"; }
c() { git config "$1" "$2"; }
p1() { git remote set-url --add origin "$B"; git push -q; }
p2() { c branch.main.pushRemote "$B"; git push -q; }
p3() { c remote.pushDefault "$B"; git push -q; }
p4() { c branch.main.remote "$B"; c branch.main.merge refs/heads/main; git push -q; }
p5() { mkdir -p .git/remotes; printf 'URL: %s\nPush: refs/heads/main\n' "$B" > .git/remotes/backup; git push -q backup; }
p6() { mkdir -p .git/branches; echo "$B#main" > .git/branches/backup; git push -q backup; }
p7() { c remote.origin.pushurl "$B"; git push -q; }
p8() { c "url.$T/other/.pushInsteadOf" "$T/good/"; git push -q; }
p9() { git push -q "$B" main; }
p10() { git remote add backup "$B"; git push -q backup main; }
p11() { c "url.$T/other/.insteadOf" "$T/good/"; git push -q; }
try "second url on origin" p1; try "branch.main.pushRemote" p2; try "remote.pushDefault" p3; try "branch.main.remote" p4
try ".git/remotes/backup" p5; try ".git/branches/backup" p6; try "origin.pushurl" p7; try "url.*.pushInsteadOf" p8
try "address typed on the command line" p9; try "a second remote, named" p10; try "url.*.insteadOf" p11
# control: a normal push must still get through all three
for h in none by-name by-address; do new; git push -q 2>/dev/null; cd "$T" || exit 2; n=$(git -C "$G" for-each-ref | wc -l); echo "control, normal push, $h: $([ "$n" -gt 0 ] && echo through || echo STOPPED)"; done

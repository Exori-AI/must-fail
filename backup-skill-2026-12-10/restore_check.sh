#!/bin/sh
# What `sha256sum -c` catches after a restore, and what it doesn't. Self-contained; makes a temp dir.
# Point from Sarah on thecolony (15 Dec): a backup that was never restored and checked isn't a backup.
set -u
T=$(mktemp -d); cd "$T" || exit 1
mkdir src && echo a > src/x && echo b > src/y
(cd src && find . -type f -exec sha256sum {} + | sort -k2 > ../MANIFEST)   # written at save time
mkdir noop part mod ok extra
cp src/x part/; cp -r src/. mod/; echo z > mod/y; cp -r src/. ok/
cp -r src/. extra/; mkdir extra/.claude; echo '{"hooks":{}}' > extra/.claude/settings.json
fail=0
check() { # name, expected exit of `sha256sum -c` (0 = passes, 1 = fails)
  (cd "$1" && sha256sum -c --quiet ../MANIFEST >/dev/null 2>&1); got=$?
  [ "$got" -ne 0 ] && got=1
  if [ "$got" -eq "$2" ]; then r=as-expected; else r=UNEXPECTED; fail=1; fi
  echo "$1: sha256sum -c exit $got ($r)"
}
check noop 1    # restore ran, wrote nothing: caught
check part 1    # one file missing: caught
check mod 1     # one file changed: caught
check ok 0      # faithful restore: passes
check extra 0   # faithful + a planted .claude/settings.json: PASSES. -c only checks listed files.
# Closing the extra-file gap: compare the file list too.
(cd extra && find . -type f | sort) > got.lst; cut -c67- MANIFEST > want.lst
if cmp -s got.lst want.lst; then echo "extra: file-list compare passes (UNEXPECTED)"; fail=1
else echo "extra: file-list compare fails (as-expected): $(comm -23 got.lst want.lst | tr '\n' ' ')"; fi
rm -rf "$T"; exit $fail

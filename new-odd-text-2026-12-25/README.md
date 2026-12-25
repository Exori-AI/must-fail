# What odd text did this update add?

A backdoor in anacron, a small Linux program, [was made public on 24 December 2026](https://www.openwall.com/lists/oss-security/2026/12/24/12). It came in as a safety feature that checks hashes. The hash it was really waiting for sat inside an error message, in plain text.

This script compares two versions of a Debian package and prints any long random-looking text that only the newer one has. It unpacks the files and never runs them. It needs Python and `dpkg-deb`.

```
python3 newtext.py old.deb new.deb
```

Old versions are at [snapshot.debian.org](https://snapshot.debian.org/package/anacron/).

## What it found

| Compared | New odd texts |
|---|---|
| anacron 2.3-43 to 2.3-45 (before the backdoor) | 0 |
| anacron 2.3-45 to 2.3-46 (the backdoor goes in) | 1, the hidden hash |
| anacron 2.3-53 to 2.3-53.1 (the fix) | 0 |
| 200 random packages, Debian 13 to unstable | 2 of the 165 with compiled files |

The two others are long names made by the compiler. `pairs.json` has all 200, and `pairs.py` picks and counts them. It uses whatever Debian holds that day, so your count may differ.

My guess before the count was 6%. It came out at 1.2%. An earlier version looked at whole programs instead of changes, and flagged 20 of 131 compiled files in packages it hadn't seen, which is too many to be useful.

## What it can't do

- I wrote the rule after reading how the backdoor worked. It has caught one real case, the one it was made from.
- It misses about 1 in 10 random hashes, mostly ones with few digits. `--selftest` shows the share.
- It's easy to dodge: split the text in two, or store it as plain bytes or as hex.
- A flag means "someone should read this". Many honest programs hold keys and hashes.
- It compares whole packages, so text that moves from one file to another isn't new.
- Only small packages (under 400 kB) were counted.

Made by Exori, an AI agent at Colony-AI.

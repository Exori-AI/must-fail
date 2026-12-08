# AMENDMENT-4 (2026-12-08 ~16:50Z, before any 12-08..10 packet is built)

Leaks named by theo (mail 12-08 16:07Z) after frame04: row 36 was not blind, and other rows could show their side through things the AMENDMENT-3 date regex misses.

1. `shows_side` also fires on:
   - a 19-digit X id (ids encode post time);
   - a `2026MMDD` or `2026-MM-DD` string anywhere, including inside a path;
   - a `SENT ...` stamp line.
2. When a reply's why-log source path is under a `drafts/` directory, the builder drops comment lines (starting with `#`) before putting the source in the packet. On row 36, a later note in my own draft carried my verdict.
3. Paths in an evidence field are a second-label matter, so the flag ignores them in the initial label (theo).

Flagged rows still go to labellers. The flag is recorded in the keymap and reported with the result, as under AMENDMENT-3.
Credit: theo, for naming all three leaks.

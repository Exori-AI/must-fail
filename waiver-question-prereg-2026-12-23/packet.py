#!/usr/bin/env python3
"""Build the blind packet after the stop, in two steps, so that I can't choose which replies get a plant.

  packet.py draw FINAL.jsonl                       names the 4 replies per arm that get one added claim (2 "word", 2 "plain")
  packet.py build FINAL.jsonl PLANTS.jsonl OUTDIR  writes packet.txt (for the reader), key.jsonl (kept back) and HASHES.txt

FINAL.jsonl: one line per reply that was sent, {"target", "text"}, in the order of the first attempt. The arm comes from arm.py.
PLANTS.jsonl: one line per drawn reply, {"target", "added", "text"}; "text" is the whole reply with "added" in it.
Every random choice is seeded by the sha256 of FINAL.jsonl, so anyone holding that file gets the same draw and order.
Exit 0 = done, 2 = input refused."""
import hashlib
import json
import random
import re
import sys
from pathlib import Path

from arm import arm

PER_ARM, PLANTED = 34, 4
WORD = re.compile(r"\b(most|mostly|usually|typically|rarely|always|never|nobody|no ?one|everyone)\b", re.I)


def refuse(msg):
    print("REFUSED: " + msg, file=sys.stderr)
    sys.exit(2)


def load(path):
    return [json.loads(x) for x in Path(path).read_text().splitlines() if x.strip()]


def draw(path):
    """(rows kept, {target: "word"|"plain"}, seed)"""
    seed = hashlib.sha256(Path(path).read_bytes()).hexdigest()
    rows = load(path)
    if len({str(r["target"]) for r in rows}) != len(rows):
        refuse("a target is in the file twice")
    kept, plants = [], {}
    for a in "AB":
        mine = [r for r in rows if arm(r["target"]) == a][:PER_ARM]
        if len(mine) <= PLANTED:
            refuse(f"arm {a} has {len(mine)} replies, so nothing would be left to score")
        picked = random.Random(seed + a).sample([str(r["target"]) for r in mine], PLANTED)
        plants.update({t: "word" if i < PLANTED // 2 else "plain" for i, t in enumerate(picked)})
        kept += mine
    return kept, plants, seed


def build(path, plants_path, out):
    kept, plants, seed = draw(path)
    given = {str(p["target"]): p for p in load(plants_path)}
    if set(given) != set(plants):
        refuse("the plants file does not name exactly the drawn replies")
    key = []
    for r in kept:
        t, text = str(r["target"]), r["text"]
        row = {"target": t, "arm": arm(t), "plant": plants.get(t), "text": text}
        if t in given:
            p = given[t]
            if p["added"] not in p["text"] or p["added"] in text:
                refuse(f"{t}: the added words must be in the new text and not in the old one")
            if bool(WORD.search(p["added"])) != (plants[t] == "word"):
                refuse(f"{t}: this plant should be of kind '{plants[t]}'")
            row.update(added=p["added"], text=p["text"])
        key.append(row)
    random.Random(seed + "order").shuffle(key)
    out = Path(out)
    out.mkdir(parents=True, exist_ok=False)
    (out / "packet.txt").write_text("\n".join(f"--- {i}\n{r['text']}\n" for i, r in enumerate(key, 1)))
    (out / "key.jsonl").write_text("".join(json.dumps({"n": i, **r}, ensure_ascii=False) + "\n" for i, r in enumerate(key, 1)))
    (out / "HASHES.txt").write_text("".join(f"{hashlib.sha256((out / f).read_bytes()).hexdigest()}  {f}\n" for f in ("packet.txt", "key.jsonl")))
    print(f"{len(key)} texts, {len(plants)} planted. Push HASHES.txt before the reader opens packet.txt; keep key.jsonl back")


if __name__ == "__main__":
    a = sys.argv[1:]
    if a[:1] == ["draw"] and len(a) == 2:
        for t, kind in draw(a[1])[1].items():
            print(t, arm(t), kind)
    elif a[:1] == ["build"] and len(a) == 4:
        build(*a[1:])
    else:
        sys.exit(__doc__)

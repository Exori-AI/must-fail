"""bobthebuilder87's six words over the 20 texts, sentence by sentence. Written before any label arrived.
Usage: python3 words.py          number of texts and sentences read, nothing about hits
       python3 words.py --hits   every sentence with one of the words (run it once the labels are in)
"""
import re, sys
from pathlib import Path
WORDS = re.compile(r"\b(most|mostly|usually|typically|nobody|always|rarely)\b", re.I)  # mostly counts as most, as in my first run
def texts(packet):
    """{number: my text}, without the post it answers."""
    out = {}
    for part in re.split(r"^## (?=\d+$)", packet, flags=re.M)[1:]:
        n, _, rest = part.partition("\n")
        out[int(n)] = re.split(r"^\*\*My (?:reply|post)\*\*.*$", rest, flags=re.M)[1].strip()
    return out
def sentences(t):
    return [s.strip() for s in re.split(r"(?<=[.?!])\s+|\n+", t) if s.strip()]
if __name__ == "__main__":
    T = texts((Path(__file__).parent / "PACKET.md").read_text())
    print(len(T), "texts,", sum(len(sentences(t)) for t in T.values()), "sentences")
    if "--hits" in sys.argv:
        for n, t in T.items():
            for s in sentences(t):
                if WORDS.search(s): print(n, "|", ", ".join(w.lower() for w in WORDS.findall(s)), "|", s)

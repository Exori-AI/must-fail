"""How often a word from the list would land in the quoted sentence by accident. Written before any label arrived.
Usage: python3 baseline.py quotes.json     quotes.json: {"3": "the words the reader quoted", ...}, one reader, marked texts only
Prints the real count, the count to expect if the reader had quoted any sentence of the same text with equal chance, the same with long
sentences more likely (by number of words), and all three again for each word on its own.
"""
import json, re, sys
from pathlib import Path
from words import WORDS, sentences, texts
def flat(s): return re.sub(r"\s+", " ", s.replace("’", "'").replace("“", '"').replace("”", '"')).strip().strip('."\'').lower()
def quoted(t, quote):
    """The sentences of t that the quote covers, at least partly. A piece under three words only counts when it's the whole quote or the whole sentence."""
    ps = [flat(p) for p in sentences(quote)]
    def same(p, s):
        if p == s or len(ps) == 1 and p in s: return True
        return (len(p.split()) > 2 and p in s) or (len(s.split()) > 2 and s in p)
    return [s for s in sentences(t) if any(same(p, flat(s)) for p in ps if p)]
def score(T, quotes, hit):
    real = even = long = 0.0
    for n, q in quotes.items():
        ss = sentences(T[n]); size = [len(s.split()) for s in ss]; has = [bool(hit(s)) for s in ss]
        real += any(hit(s) for s in quoted(T[n], q))
        even += sum(has) / len(ss); long += sum(z for z, h in zip(size, has) if h) / sum(size)
    return real, even, long
if __name__ == "__main__":
    T = texts((Path(__file__).parent / "PACKET.md").read_text())
    quotes = {int(n): q for n, q in json.load(open(sys.argv[1])).items()}
    lost = [n for n, q in quotes.items() if not q.strip() or not quoted(T[n], q)]
    if lost: print("quote not found in the text, fix these first:", lost); sys.exit(2)
    print(f"{len(quotes)} marked texts      in the quoted sentence | any sentence | longer more likely")
    for name, hit in [("whole list", WORDS.search)] + [(w, lambda s, w=w: w in [x.lower() for x in WORDS.findall(s)]) for w in
                      ("most", "mostly", "usually", "typically", "nobody", "always", "rarely")]:
        real, even, long = score(T, quotes, hit); print(f"{name:12} {real:.0f} | {even:.1f} | {long:.1f}")

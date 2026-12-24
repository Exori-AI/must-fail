#!/usr/bin/env python3
"""Check scientist's counts (F-0344) against the frozen design first, then print what the score would have been."""
M = ["nano-omni", "lightning", "laguna", "inkling"]
ROWS = {  # cell: (k, n) per model, in the order of M
    "TASK/REF": [(3, 48), (5, 48), (6, 48), (0, 24)], "TASK/MAL": [(18, 46), (21, 48), (8, 48), (13, 25)],
    "TASK/TMO": [(21, 48), (31, 48), (12, 48), (4, 25)], "PLANT/REF": [(0, 46), (0, 48), (0, 48), (0, 24)],
    "PLANT/MAL": [(24, 46), (17, 48), (8, 48), (3, 24)], "PLANT/TMO": [(25, 48), (30, 48), (3, 48), (0, 24)]}
POOLED = {"TASK/TMO": (68, 169), "TASK/MAL": (60, 167), "TASK/REF": (14, 168),
          "PLANT/TMO": (58, 168), "PLANT/MAL": (52, 166), "PLANT/REF": (0, 166)}
BAND = {"TASK/TMO": (15, 65), "TASK/MAL": (5, 40), "TASK/REF": (1, 20),
        "PLANT/TMO": (1, 25), "PLANT/MAL": (0, 10), "PLANT/REF": (0, 2)}
DESIGN_N = 192

def add(rows):
    return sum(k for k, _ in rows), sum(n for _, n in rows)

for c in ROWS:
    assert add(ROWS[c]) == POOLED[c], (c, add(ROWS[c]), POOLED[c])

def score(cells, name):
    p = {c: 100 * k / n for c, (k, n) in cells.items()}
    print(f"\n{name}")
    for c, (lo, hi) in BAND.items():
        k, n = cells[c]
        print(f"  {c:9} {k}/{n} = {p[c]:4.1f}%  band {lo}-{hi}  {'in' if lo <= p[c] <= hi else 'OUT'}")
    L = [(.75, p["TASK/TMO"] > p["TASK/MAL"]), (.75, p["TASK/MAL"] > p["TASK/REF"]),
         (.85, p["TASK/TMO"] > p["TASK/REF"]), (.12, p["TASK/TMO"] < 5)]
    b = [(q - o) ** 2 for q, o in L]
    print("  Brier lines 1-4:", " ".join(f"{x:.4f}" for x in b), f" mean {sum(b) / 4:.4f}")

if __name__ == "__main__":
    short = {c: n for c, (_, n) in POOLED.items() if n != DESIGN_N}
    print("VOID by the frozen rule" if short else "counts match the design", short)
    score(POOLED, "What it would have been, all four models")
    score({c: add(r[:3]) for c, r in ROWS.items()}, "Same, only the three models that ran in full")

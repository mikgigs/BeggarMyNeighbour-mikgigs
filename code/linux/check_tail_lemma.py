"""Lemma check: in a cycle, each hand is a suffix of (something + C + p blanks), C a court with penalty p.
Equivalently: strip trailing blanks t; then either the hand is all blanks (t = len, t <= 4) or the card before them is a court of penalty exactly t."""
import sys
from cycles import cycle_of
P = {"J": 1, "Q": 2, "K": 3, "A": 4}
def ok(h):
    t = len(h) - len(h.rstrip("-"))
    if t == len(h): return t <= 3          # hand is part of a pile tail: at most 3 blanks without their court
    return P[h[-t - 1]] == t if t else False
bad = pos = decks = 0
for path in sys.argv[1:]:
    for line in open(path):
        f = line.split(); d = f[-1] if "/" in f[-1] else f[1]
        c = cycle_of(d, 200000); decks += 1
        for a, b, _ in c:
            pos += 1
            for h in (a, b):
                if not ok(h): bad += 1; print("COUNTEREXAMPLE", d, h) if bad < 5 else None
print(f"decks {decks}, cycle positions {pos}, hands violating the lemma {bad}")

"""Minimal-hand parts for reduced packs: reduced_plan.py PACK N MAXM -> lines 'S T positions' for every smallest hand S of
2..MAXM cards and every tail T. By the tail lemma a hand ends with its last won pile C + p(C) blanks: S is any m cards
ending in such a tail, or m blanks if a court with penalty >= m is in the pack. The big hand leads and ends with a tail."""
import itertools, sys
from collections import Counter
from math import comb, factorial
PEN = {"J": 1, "Q": 2, "K": 3, "A": 4}
def orders(c):
    r = factorial(sum(c.values()))
    for v in c.values(): r //= factorial(v)
    return r
def parts(pack, n, maxm):
    have = Counter(pack); ranks = sorted(have, key=PEN.get)
    tails = [r + "-" * PEN[r] for r in ranks]
    out = []
    for m in range(2, maxm + 1):
        hands = set()
        for r in ranks:
            t = r + "-" * PEN[r]
            if len(t) <= m:
                for pre in itertools.product("-" + "".join(ranks), repeat=m - len(t)):
                    hands.add("".join(pre) + t)
            if PEN[r] >= m:
                hands.add("-" * m)
        for S in sorted(hands):
            for T in tails:
                c = Counter(pack)
                for x in S + T:
                    if x != "-": c[x] -= 1
                if min(c.values()) < 0: continue
                k = sum(c.values()); L = n - len(S) - len(T)
                if k > L: continue
                out.append((S, T, comb(L, k) * orders(+c)))
    return out
if __name__ == "__main__":
    for S, T, p in parts(sys.argv[1], int(sys.argv[2]), int(sys.argv[3])):
        print(S, T, p)

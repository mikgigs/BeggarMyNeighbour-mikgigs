"""Exact predecessors and the Garden-of-Eden criterion.
Position (A, B, p): p = player to lead = winner of the previous trick. pred(pos) lists every position whose next trick
gives pos. Criterion (Lemma R1): pred(pos) is non-empty iff the leader's hand ends with a court X followed by exactly
pen(X) blanks (X then 1/2/3/4 blanks for J/Q/K/A).
Usage: python3 reach_pred.py   (exhaustive check on all positions up to 9 cards, random check, cycle check)"""
import itertools, random, json, ast, sys
from cycles import trick, cycle_of
PEN = {"-": 0, "J": 1, "Q": 2, "K": 3, "A": 4}

def replay(pile, q):
    got = ([], []); p = q; battle, owed = False, 1
    for c in pile:
        if owed <= 0: return None
        got[p].append(c)
        if c == "-":
            if battle: owed -= 1
            else: p ^= 1
        else: battle, owed = True, PEN[c]; p ^= 1
    if owed != 0 or not battle: return None
    return "".join(got[0]), "".join(got[1]), p ^ 1

def pred(pos):
    a, b, p = pos; w = (a, b)[p]; out = []
    for L in range(2, len(w) + 1):
        pile = w[-L:]
        if pile[-1] != "-": continue
        rest = [a, b]; rest[p] = w[:-L]
        for q in (0, 1):
            r = replay(pile, q)
            if r is not None and r[2] == p:
                x = (r[0] + rest[0], r[1] + rest[1], q)
                if x[0] and x[1]: out.append(x)
    return out

def criterion(pos):
    a, b, p = pos; w = (a, b)[p]; t = len(w) - len(w.rstrip("-"))
    return 1 <= t <= 4 and len(w) > t and PEN[w[-t - 1]] == t

if __name__ == "__main__":
    # 1. every predecessor really leads to pos (soundness) and criterion <=> non-empty (exhaustive, small)
    bad = 0; tot = 0
    for n in range(2, 10):
        for s in itertools.product("-JQKA", repeat=n):
            s = "".join(s)
            for k in range(1, n):
                for p in (0, 1):
                    pos = (s[:k], s[k:], p); P = pred(pos); tot += 1
                    if bool(P) != criterion(pos): bad += 1
                    for x in P:
                        if trick(*x) != pos: bad += 1
    print(f"exhaustive (all positions up to 9 cards): {tot} positions, mismatches {bad}")
    # 2. completeness: for random positions, every position whose trick lands on pos is in pred(pos)
    rnd = random.Random(1); miss = 0; N = 0
    for _ in range(300000):
        n = rnd.randint(3, 14); s = "".join(rnd.choice("-----JQKA") for _ in range(n)); k = rnd.randint(1, n - 1)
        x = (s[:k], s[k:], rnd.randint(0, 1)); y = trick(*x)
        if y is None: continue
        N += 1
        if x not in pred(y): miss += 1
    print(f"completeness on {N} random forward steps: missing predecessors {miss}")

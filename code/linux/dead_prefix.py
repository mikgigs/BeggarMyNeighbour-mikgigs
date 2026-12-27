"""Computer-assisted lemma: at a position where the small hand is S (between tricks, big hand to lead), a big-hand
PREFIX p is DEAD if the game provably ends before the big hand has to play past p, whatever follows p.
Dead prefixes can never occur at that point of a cycle, so a search may skip them.
Usage: python3 dead_prefix.py K  (prefix length) -> share of positions removed, for the 42-card c=3 pack weights"""
import sys, itertools
PEN = {"J": 1, "Q": 2, "K": 3, "A": 4}
def dead(S, p):
    h = [list(p) + [None], list(S)]; mover = 0   # None = the unknown rest of the big hand; won piles go behind it
    for _ in range(200):   # a loop inside the prefix is not 'dead'
        pile = []; owed, pay = 1, False
        while owed > 0:
            if not h[mover]:
                return mover == 1 or len(h[0]) == 0 and False   # small hand empty while it must play -> ends (dead); big hand beyond p -> unknown
            c = h[mover].pop(0)
            if c is None: return False      # big hand must play past the prefix: not decided
            pile.append(c)
            if c in PEN: owed, pay = PEN[c], True; mover ^= 1
            elif pay: owed -= 1
            else: mover ^= 1
        mover ^= 1; h[mover] += pile
        if not h[1]: return True          # small hand empty after the trick -> game ends
    return False
K = int(sys.argv[1]) if len(sys.argv) > 1 else 6
# weights: probability of each card in the big hand body for 42 cards c=3 (about 30 blanks, 12 courts minus those in S/tail)
w = {"-": 0.72, "J": 0.07, "Q": 0.07, "K": 0.07, "A": 0.07}
for S in ["J-", "QJ-", "KJ-", "AJ-", "JJ-", "-J-", "Q--"]:
    gone = 0.0; nd = 0
    for p in itertools.product("-JQKA", repeat=K):
        p = "".join(p)
        if dead(S, p): gone += eval("*".join(str(w[c]) for c in p)); nd += 1
    print(f"small hand {S:4}: {nd}/{5**K} prefixes of length {K} dead; share of positions removed about {100*gone:.1f}%")

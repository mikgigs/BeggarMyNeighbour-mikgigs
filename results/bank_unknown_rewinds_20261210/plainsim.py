"""Plain-rules Beggar-My-Neighbour (independent of process_skeleton): deal 'A/B', index 0 = top card, player 0 leads.
Infinite = a state (hand0, hand1, turn, pile empty) repeats."""
import sys
from collections import deque
PEN = {"J": 1, "Q": 2, "K": 3, "A": 4}
def infinite(a, b, cap=10**6):
    h = [deque(a), deque(b)]; turn = 0; seen = set(); pile = []; owe = 0; last = None
    for _ in range(cap):
        if not pile:
            s = ("".join(h[0]), "".join(h[1]), turn)
            if s in seen: return True
            seen.add(s)
        if not h[turn]: return False
        c = h[turn].popleft(); pile.append(c)
        if c in PEN: owe = PEN[c]; last = turn; turn ^= 1; continue
        if owe:
            owe -= 1
            if owe == 0:
                h[last].extend(pile); pile = []; turn = last
            continue
        turn ^= 1
    return None
if __name__ == "__main__":
    bad = n = 0
    for l in open(sys.argv[1]):
        d = l.split()[0]; a, b = d.split("/"); r = infinite(a, b); n += 1
        if r is not True: bad += 1; print("NOT INFINITE", d, r)
    print(n, "deals,", bad, "not infinite")

"""Replay check for submitted deals, for any pack: each line is P/Q, top card first, the left player moves first. A deal passes
if a position repeats, which proves that the game never ends. Usage: check_deals.py FILE..."""
import sys
from collections import deque

PENALTY = {"J": 1, "Q": 2, "K": 3, "A": 4}


def repeats(deal, limit=2000000):
    first, second = deal.split("/")
    hands = (deque(first), deque(second))
    mover, seen, tricks = 0, set(), 0
    while hands[0] and hands[1] and tricks < limit:
        state = ("".join(hands[0]), "".join(hands[1]), mover)
        if state in seen:
            return True
        seen.add(state)
        pile, owed, paying = [], 1, False
        while owed > 0 and hands[mover]:
            card = hands[mover].popleft()
            pile.append(card)
            if card in PENALTY:
                owed, paying = PENALTY[card], True
                mover ^= 1
            elif paying:
                owed -= 1
            else:
                mover ^= 1
        if owed > 0:
            return False
        mover ^= 1
        hands[mover].extend(pile)
        tricks += 1
    return False


for name in sys.argv[1:]:
    deals = [w for line in open(name) for w in line.split() if "/" in w]
    bad = [d for d in deals if not repeats(d)]
    print(f"{name}: {len(deals)} deals, {len(deals) - len(bad)} never end, {len(bad)} failed")
    for d in bad[:10]:
        print("  FAILED", d)

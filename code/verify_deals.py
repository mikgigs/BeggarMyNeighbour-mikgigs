"""Independent check of the deals in deals_cycle_A.txt to deals_cycle_D.txt and deals_52_all.txt (all 8,064 known equal deals).

Each line is `player1hand/player2hand`, top card first, Player 1 leads; `-` is a non-court card. For every deal
this plays the game and reports the trick at which a position first repeats, and the cycle length. A repeated
position (both hands and the player to move) proves that the game never ends, because the rules are deterministic.
"""
import sys
from collections import Counter, deque

PENALTY = {"J": 1, "Q": 2, "K": 3, "A": 4}


def play_until_repeat(deal):
    first, second = deal.split("/")
    hands = (deque(first), deque(second))
    mover = 0
    seen = {}
    trick = 0
    while hands[0] and hands[1]:
        state = ("".join(hands[0]), "".join(hands[1]), mover)
        if state in seen:
            return seen[state], trick - seen[state]
        seen[state] = trick
        pile, owed, in_payment = [], 1, False
        while owed > 0 and hands[mover]:
            card = hands[mover].popleft()
            pile.append(card)
            if card in PENALTY:
                owed, in_payment = PENALTY[card], True
                mover ^= 1
            elif in_payment:
                owed -= 1
            else:
                mover ^= 1
        mover ^= 1
        hands[mover].extend(pile)
        trick += 1
    return None


def check(path):
    deals = [line.strip() for line in open(path) if line.strip()]
    results = Counter()
    for deal in deals:
        cards = deal.replace("/", "")
        assert len(deal.split("/")[0]) == 26 and len(deal.split("/")[1]) == 26, deal
        assert all(cards.count(c) == 4 for c in "JQKA") and cards.count("-") == 36, deal
        outcome = play_until_repeat(deal)
        assert outcome is not None, deal
        lead_in, length = outcome
        results[(lead_in, length)] += 1
    print(f"{path}: {len(deals)} deals, every one repeats. (tricks before entry, cycle length): {sorted(results.items())}")


if __name__ == "__main__":
    for name in sys.argv[1:] or ["deals_cycle_A.txt", "deals_cycle_B.txt", "deals_cycle_C.txt", "deals_cycle_D.txt", "deals_52_all.txt"]:
        check(name)

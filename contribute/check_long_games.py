"""Replay check for long finite games of the standard pack, and merge into the top list.

Each input line is `CARDS TRICKS DECK` or just `DECK`. DECK has 52 characters, the first player's 26 cards then the
second player's (top card first, `-` = blank, the first player leads), with or without a `/` in the middle.
A game is replayed from the rules; its length is the number of cards played and the number of tricks.

  python contribute/check_long_games.py my_games.txt                 # check: print the replayed length of each game
  python contribute/check_long_games.py my_games.txt --merge         # also merge the games into the top 100,000 list

The replayed length is the one kept. A stated length more than one card away from the replay is rejected; one card
away is accepted with the replayed length (some engines behind the early list count one card fewer in a few endings).
The list keeps the 100,000 longest distinct decks, longest first."""
import sys

PENALTY = {"J": 1, "Q": 2, "K": 3, "A": 4}
TOP = "results/longest_games/top100k_turns_tricks_deck.txt"
KEEP = 100000


def play(deck, limit=100000):
    """Cards played and tricks of the game, or None if it passes `limit` cards (then it is probably infinite)."""
    h = [list(deck[:26])[::-1], list(deck[26:])[::-1]]   # reversed: pop() takes the top card
    mover, cards, tricks = 0, 0, 0
    while True:
        pile, owed, paying = [], 1, False
        while owed > 0:
            if not h[mover]:
                return cards, tricks + (1 if pile else 0)
            c = h[mover].pop()
            pile.append(c)
            cards += 1
            if c in PENALTY:
                owed, paying = PENALTY[c], True
                mover ^= 1
            elif paying:
                owed -= 1
            else:
                mover ^= 1
        mover ^= 1                                       # the player who laid the last court takes the pile
        h[mover][:0] = pile[::-1]
        tricks += 1
        if not h[0] or not h[1]:                         # one player holds every card: the game is over
            return cards, tricks
        if cards > limit:
            return None


def parse(line):
    w = line.split()
    if not w:
        return None
    deck = w[-1].replace("/", "")
    if len(deck) != 52 or sorted(deck) != sorted("A" * 4 + "K" * 4 + "Q" * 4 + "J" * 4 + "-" * 36):
        raise ValueError(f"not a standard 52-card deck: {w[-1]}")
    stated = (int(w[0]), int(w[1])) if len(w) >= 3 else None
    return deck, stated


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    merge = "--merge" in sys.argv
    good, bad = {}, 0
    for name in args:
        for line in open(name):
            try:
                p = parse(line)
            except ValueError as e:
                print("  BAD", e); bad += 1; continue
            if not p:
                continue
            deck, stated = p
            got = play(deck)
            if got is None:
                print(f"  NOT FINITE within 100,000 cards: {deck}"); bad += 1; continue
            if stated and abs(stated[0] - got[0]) > 1:
                print(f"  MISMATCH {deck}: stated {stated[0]} cards, replay {got[0]}"); bad += 1; continue
            good[deck] = got
    print(f"{len(good)} games checked, {bad} rejected; longest {max((g[0] for g in good.values()), default=0):,} cards")
    if not merge:
        return
    rows = {}
    for line in open(TOP):
        c, t, d = line.split()
        rows[d] = (int(c), int(t))
    old_cut = min(c for c, _ in rows.values())
    new = sum(1 for d in good if d not in rows)
    rows.update(good)
    best = sorted(rows.items(), key=lambda x: (-x[1][0], x[0]))[:KEEP]
    with open(TOP, "w") as f:
        f.writelines(f"{c} {t} {d}\n" for d, (c, t) in best)
    print(f"merged: {new} new decks; list cut-off {old_cut:,} -> {best[-1][1][0]:,} cards; top {best[0][1][0]:,}")


if __name__ == "__main__":
    main()

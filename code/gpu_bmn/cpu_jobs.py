"""Helpers shared by the merge and rewind scripts: replay a deck to an exact repeat, read the master list of infinite
decks, append replayed new decks to it, and print progress lines. Run the scripts from the code/ folder."""
import multiprocessing as mp
import time
from collections import deque

M = "ALL_INFINITE_DECKS_MASTER.txt"
PEN = {"-": 0, "J": 1, "Q": 2, "K": 3, "A": 4}


def status(text):
    print(time.strftime("%m-%d %H:%M ") + text, flush=True)


def summary(what, result):
    """Print a summary line of a finished step."""
    print(f"{what}: {result}", flush=True)


def repeat_turn(deck):
    x, y = deck.split("/")
    a, b = deque(x), deque(y)
    seen = set()
    p, turns = 0, 0
    while a and b:
        key = ("".join(a), "".join(b), p)
        if key in seen:
            return deck, turns
        seen.add(key)
        hands = (a, b)
        pile = []
        battle, to_play = False, 1
        while to_play > 0:
            h = hands[p]
            if not h:
                break
            c = h.popleft()
            turns += 1
            pile.append(c)
            if c == "-":
                if battle:
                    to_play -= 1
                else:
                    p ^= 1
            else:
                battle, to_play = True, PEN[c]
                p ^= 1
        p ^= 1
        hands[p].extend(pile)
    return deck, None



def master_decks():
    have = set()
    for line in open(M, encoding="utf-8"):
        if not line.startswith("#"):
            have.add(line.split()[3])
    return have



def merge(rows, source, note):
    """rows: (courts, size, deck). Replays every deck, then appends those not already listed."""
    have = master_decks()
    fresh = []
    for c, n, d in rows:
        if d not in have:
            have.add(d)
            fresh.append((c, n, d))
    with mp.Pool(8) as pool:
        done = pool.map(repeat_turn, [r[2] for r in fresh], chunksize=50)
    turns = dict(done)
    bad = [d for d, t in done if t is None]
    assert not bad, ("not infinite", bad[:3])
    with open(M, "a", encoding="utf-8", newline="") as out:
        out.writelines(f"{c} {n} {turns[d]} {d} {source}\n" for c, n, d in fresh)
    total = sum(1 for line in open(M, encoding="utf-8") if not line.startswith("#"))
    return len(fresh), total

"""Freed-block input: layouts of A-D with one block freed. Starts at the 2-card hand before the block, so that the block's cards
are the front of the big hand, and moves one or two courts inside those cards. The first layout is the original, as control.

Usage: make_d1.py LAYOUTS_PER_CASE
"""
import random
import sys
from collections import deque

sys.path.insert(0, "gpu_bmn")
sys.path.insert(0, "gpu_bmn/plan")
import process_skeleton as ps  # noqa: E402
from reach_analysis import blocks  # noqa: E402

LIMIT = int(sys.argv[1])
NAMES = {"1001": "b", "100100": "d", "10000100": "a", "100010000": "c"}


def seen_in_block(state, tricks):
    """Cards of the big hand first played during the next tricks."""
    a, b, p = state
    big = 0 if len(a) > 2 else 1
    hands = (deque((0, i, c) for i, c in enumerate(a)), deque((1, i, c) for i, c in enumerate(b)))
    seen = 0
    for _ in range(tricks):
        pile = []
        battle, to = False, 1
        while to > 0:
            card = hands[p].popleft()
            pile.append(card)
            if card[0] == big:
                seen = max(seen, card[1] + 1)
            if card[2] == "-":
                if battle:
                    to -= 1
                else:
                    p ^= 1
            else:
                battle, to = True, ps.PEN[card[2]]
                p ^= 1
        p ^= 1
        hands[p].extend(pile)
    return seen


def main():
    rng = random.Random(20261103)
    for name in "ABCD":
        x, y = open(f"arxiv_draft/deals_cycle_{name}.txt").readline().strip().split("/")
        st = ps.loop_of((x, y, 0))
        bl, _ = blocks(st)
        junctions = [i for i, s in enumerate(st) if min(len(s[0]), len(s[1])) == 2]
        done = set()
        for j, block in zip(junctions, bl):
            label = NAMES.get(block[0])
            if not label or label in done:
                continue
            done.add(label)
            s = st[j]
            big = 0 if len(s[0]) > 2 else 1
            assert s[2] == big and s[1 - big] == "J-"
            k = seen_in_block(s, len(block[0]))
            hand = "".join("X" if c != "-" else "-" for c in s[big])
            courts = [i for i in range(k) if hand[i] == "X"]
            spaces = [i for i in range(k) if hand[i] == "-"]
            one, two = [], []
            for c in courts:
                for e in spaces:
                    h = list(hand)
                    h[c], h[e] = "-", "X"
                    one.append("".join(h))
            for n in range(LIMIT * 4):
                c1, c2 = rng.sample(courts, 2)
                e1, e2 = rng.sample(spaces, 2)
                h = list(hand)
                h[c1], h[e1], h[c2], h[e2] = "-", "X", "-", "X"
                two.append("".join(h))
            rng.shuffle(one)
            rng.shuffle(two)
            out = list(dict.fromkeys([hand] + one + two))[:LIMIT]
            path = f"gpu_bmn/plan/d1_{name}_{label}.txt"
            with open(path, "w", newline="\n") as o:
                for h in out:
                    o.write(h + "/X-\n")
            print(f"{name} block {label} word {block[0]}: front cards {k}, courts {len(courts)}, one move {len(one)}, layouts {len(out)}")


if __name__ == "__main__":
    main()

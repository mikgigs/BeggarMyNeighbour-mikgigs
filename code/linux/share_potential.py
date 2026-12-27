"""How much play can be shared by positions with the same big-hand prefix of length D? For live random positions,
count the cards played until the game first needs big-hand body card D (index D), versus the whole game (v4 rules).
Usage: python3 share_potential.py N PACK S T SAMPLES"""
import sys, random
from collections import deque
from squeeze import judge
PEN = {"J": 1, "Q": 2, "K": 3, "A": 4}
def play(big, small, L):
    # big cards tagged with body index; piles carry None tags (known cards)
    h = [deque((c, i if i < L else None) for i, c in enumerate(big)), deque((c, None) for c in small)]
    m = len(small); mover = 0; cards = 0; start = small + "/" + big; need = {}
    while True:
        pile = []; owed, pay = 1, False
        while owed > 0:
            if not h[mover]: return cards, need
            c, tag = h[mover].popleft()
            if tag is not None and tag not in need: need[tag] = cards      # cards played before body card #tag is needed
            pile.append((c, None)); cards += 1
            if c in PEN: owed, pay = PEN[c], True; mover ^= 1
            elif pay: owed -= 1
            else: mover ^= 1
        mover ^= 1; h[mover].extend(pile)
        lo = min(len(h[0]), len(h[1]))
        if lo < m: return cards, need
        if lo == m:
            s = "".join(x for x, _ in (h[0] if len(h[0]) == m else h[1])); b = "".join(x for x, _ in (h[1] if len(h[0]) == m else h[0]))
            if s + "/" + b <= start: return cards, need
        if cards > 20000: return cards, need
N, pack, S, T, ns = int(sys.argv[1]), sys.argv[2], sys.argv[3], sys.argv[4], int(sys.argv[5])
rnd = random.Random(2); rest = list(pack)
for ch in S + T:
    if ch != "-": rest.remove(ch)
L = N - len(S) - len(T); tot = 0; shared = {D: 0 for D in (12, 16, 20, 24, 28)}; n = 0
while n < ns:
    body = rest + ["-"] * (L - len(rest)); rnd.shuffle(body); big = "".join(body) + T
    if judge(S, big[:12], True) == "dead": continue
    n += 1; c, need = play(big, S, L); tot += c
    for D in shared: shared[D] += need.get(D, c)
print(f"{S}/{T} N={N}: live games mean {tot / ns:.1f} cards; share of the work done before body card D is needed: " +
      ", ".join(f"D={D}: {100 * v / tot:.0f}%" for D, v in shared.items()))

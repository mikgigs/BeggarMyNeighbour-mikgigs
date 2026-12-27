"""Gain of the per-position A/K family reduction (Prop. prop:swap, L=2) on top of v4 rules: for live random positions,
play the v4-style game (stop at small < m, smaller junction under the K=A order, end, cap) and record whether some K or A
ever has 3 blanks paid. Work model: a family of F members costs 1 game if its representative never violates and does not
loop, else F games. Usage: python3 family_gain.py N PACK S T SAMPLES"""
import sys, random
from collections import deque
from math import comb
from squeeze import judge
PEN = {"J": 1, "Q": 2, "K": 3, "A": 4}
H = str.maketrans("A", "K")
def play(big, small, cap=20000):
    h = [deque(big), deque(small)]; m = len(small); mover = 0; cards = 0; viol = False
    start = (small + "/" + big).translate(H)
    while True:
        pile = []; owed, pay, cur, paid = 1, False, None, 0
        while owed > 0:
            if not h[mover]: return "end", cards, viol
            c = h[mover].popleft(); pile.append(c); cards += 1
            if c in PEN: owed, pay, cur, paid = PEN[c], True, c, 0; mover ^= 1
            elif pay:
                owed -= 1; paid += 1
                if cur in "KA" and paid >= 3: viol = True
            else: mover ^= 1
        mover ^= 1; h[mover].extend(pile)
        lo = min(len(h[0]), len(h[1]))
        if lo < m: return "below", cards, viol
        if lo == m:
            s = "".join(h[0] if len(h[0]) == m else h[1]); b = "".join(h[1] if len(h[0]) == m else h[0])
            key = (s + "/" + b).translate(H)
            if key < start: return "smaller", cards, viol
            if s + "/" + b == small + "/" + big: return "loop", cards, viol
        if cards > cap: return "cap", cards, viol
N, pack, S, T, ns = int(sys.argv[1]), sys.argv[2], sys.argv[3], sys.argv[4], int(sys.argv[5])
rest = list(pack)
for ch in S + T:
    if ch != "-": rest.remove(ch)
nK, nA = rest.count("K"), rest.count("A"); F = comb(nK + nA, nK)
rnd = random.Random(5); L = N - len(S) - len(T); w4 = wf = 0; nv = 0; n = 0
while n < ns:
    body = rest + ["-"] * (L - len(rest)); rnd.shuffle(body); big = "".join(body) + T
    if judge(S, big[:12], True) == "dead": continue
    n += 1; why, c, v = play(big, S)
    w4 += c                                   # v4: every member played -> per member cost c
    wf += c / F if not v and why != "loop" else c   # family: representative covers all members
    nv += not v
print(f"{S}/{T} N={N}: family size {F}; games with no K/A paid 3 blanks: {100 * nv / ns:.0f}%; work left vs v4: {100 * wf / w4:.0f}%")

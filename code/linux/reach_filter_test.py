"""Effect on GPU work of a closest-hand filter (NOT proved: closest >= T is an observation for reachable cycles) combined
with a 'pre-peak' canonical junction (proved-complete canonical choice: the junction whose following segment holds the
cycle's highest small hand; ties by lexicographic order). Rules from start p:
  stop if the small hand < m (as before);
  at each junction q != p: let peak = largest small hand since the previous junction;
     first junction: stop if peak1 < T (cycle would have closest < T, or p is not its pre-peak junction);
     later junctions: stop if peak > peak1, or peak == peak1 and q < p (p is not the canonical junction).
Compared with the v4 rules (lexicographic canonical junction). Usage: python3 reach_filter_test.py N PACK S T SAMPLES THRESH"""
import sys, random
from collections import deque
from squeeze import judge
PEN = {"J": 1, "Q": 2, "K": 3, "A": 4}
def play(big, small, mode, TH, cap=20000):
    h = [deque(big), deque(small)]; m = len(small); mover = 0; cards = 0; start = small + "/" + big
    seg = m; peak1 = None
    while True:
        pile = []; owed, pay = 1, False
        while owed > 0:
            if not h[mover]: return cards
            c = h[mover].popleft(); pile.append(c); cards += 1
            if c in PEN: owed, pay = PEN[c], True; mover ^= 1
            elif pay: owed -= 1
            else: mover ^= 1
        mover ^= 1; h[mover].extend(pile)
        lo = min(len(h[0]), len(h[1])); seg = max(seg, lo)
        if lo < m: return cards
        if lo == m:
            s = "".join(h[0] if len(h[0]) == m else h[1]); b = "".join(h[1] if len(h[0]) == m else h[0]); key = s + "/" + b
            if key == start: return cards
            if mode == "lex":
                if key < start: return cards
            else:
                if peak1 is None:
                    peak1 = seg
                    if peak1 < TH: return cards
                elif seg > peak1 or (seg == peak1 and key < start): return cards
            seg = m
        if cards > cap: return cards
N, pack, S, T, ns, TH = int(sys.argv[1]), sys.argv[2], sys.argv[3], sys.argv[4], int(sys.argv[5]), int(sys.argv[6])
rnd = random.Random(5); rest = list(pack)
for ch in S + T:
    if ch != "-": rest.remove(ch)
L = N - len(S) - len(T); a = b = 0; n = 0
while n < ns:
    body = rest + ["-"] * (L - len(rest)); rnd.shuffle(body); big = "".join(body) + T
    if judge(S, big[:12], True) == "dead": continue
    n += 1; a += play(big, S, "lex", TH); b += play(big, S, "peak", TH)
print(f"{S}/{T} N={N} threshold {TH}: work with closest filter = {100 * b / a:.1f}% of v4 work ({ns} live positions)")

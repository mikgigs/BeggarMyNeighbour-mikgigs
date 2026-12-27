"""Where does GPU time go after Lemmas 5+6? Sample random live positions of a part, play with the v4 rules and record:
how the game ends, its length, the largest size the small-hand player reaches, how many junctions it passes, and the
number of tricks until the small hand first reaches 2m. Usage: python3 long_games.py N PACK S T SAMPLES"""
import sys, random, collections
from collections import deque
from squeeze import judge
PEN = {"J": 1, "Q": 2, "K": 3, "A": 4}
def play(big, small, cap=20000):
    h = [deque(big), deque(small)]; m = len(small); mover = 0; cards = 0; start = small + "/" + big
    peak = m; junc = 0; owner_small = 1; tricks = 0
    while True:
        pile = []; owed, pay = 1, False
        while owed > 0:
            if not h[mover]: return "hand empty mid-trick", cards, peak, junc, tricks
            c = h[mover].popleft(); pile.append(c); cards += 1
            if c in PEN: owed, pay = PEN[c], True; mover ^= 1
            elif pay: owed -= 1
            else: mover ^= 1
        mover ^= 1; h[mover].extend(pile); tricks += 1
        lo = min(len(h[0]), len(h[1])); peak = max(peak, lo)
        if lo < m: return "small below m", cards, peak, junc, tricks
        if lo == m:
            junc += 1
            s = "".join(h[0] if len(h[0]) == m else h[1]); b = "".join(h[1] if len(h[0]) == m else h[0])
            if s + "/" + b == start: return "LOOP", cards, peak, junc, tricks
            if s + "/" + b < start: return "smaller junction", cards, peak, junc, tricks
        if cards > cap: return "cap", cards, peak, junc, tricks
N, pack, S, T, ns = int(sys.argv[1]), sys.argv[2], sys.argv[3], sys.argv[4], int(sys.argv[5])
rnd = random.Random(1); rest = list(pack)
for ch in S + T:
    if ch != "-": rest.remove(ch)
L = N - len(S) - len(T); rows = []
while len(rows) < ns:
    body = rest + ["-"] * (L - len(rest)); rnd.shuffle(body); big = "".join(body) + T
    if judge(S, big[:12], True) == "dead": continue
    rows.append(play(big, S))
tot = sum(r[1] for r in rows)
print(f"{S}/{T} N={N}: {ns} live positions, mean {tot / ns:.1f} cards")
by = collections.defaultdict(list)
for r in rows: by[r[0]].append(r)
for k, v in sorted(by.items(), key=lambda x: -sum(r[1] for r in x[1])):
    print(f"  {k:22}: {len(v):5} games, {100 * sum(r[1] for r in v) / tot:5.1f}% of the work, mean {sum(r[1] for r in v) / len(v):6.1f} cards, "
          f"mean peak small hand {sum(r[2] for r in v) / len(v):5.1f}, games passing a junction {sum(r[3] > 0 for r in v)}")
for lim in (50, 100, 200, 400, 1000):
    print(f"  work in games longer than {lim:4} cards: {100 * sum(r[1] for r in rows if r[1] > lim) / tot:5.1f}%  ({sum(r[1] > lim for r in rows)} games)")

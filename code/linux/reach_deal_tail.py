"""Lemma R3 check: if in the game from a deal one player wins no trick before the deal enters its cycle, that player's
dealt hand ends with a court X followed by exactly pen(X) blanks (because on the cycle every hand ends with its last
won pile, Lemma 2, and that player's bottom cards are still the dealt ones). Also: how often each case occurs, and
the share of all equal deals that satisfy the tail condition for hand 1 / hand 2 (random equal deals).
Usage: python3 reach_deal_tail.py"""
import random, collections
from cycles import trick
from reach_pred import criterion
def tail_ok(h):
    t = len(h) - len(h.rstrip("-")); P = {"J": 1, "Q": 2, "K": 3, "A": 4}
    return 1 <= t <= 4 and len(h) > t and P.get(h[-t - 1]) == t
def info(d):
    a, b = d.split("/"); st = (a, b, 0); seen = {}; seq = []
    while st and st not in seen:
        seen[st] = len(seq); seq.append(st); st = trick(*st)
        if len(seq) > 100000: return None
    if st is None: return None
    k = seen[st]; winners = {seq[i + 1][2] for i in range(k)} if k else set()
    return k, winners, a, b
cnt = collections.Counter(); bad = []
for l in open("../ALL_INFINITE_DECKS_MASTER.txt"):
    f = l.split()
    if not f or f[0] not in "34": continue
    if f[0] == "4" and int(f[1]) < 38: continue
    r = info(f[3])
    if not r: continue
    k, W, a, b = r
    for pl, h in ((0, a), (1, b)):
        if pl not in W:
            cnt["player without a win before entry"] += 1
            if tail_ok(h): cnt["  ... dealt hand ends with X + pen(X) blanks"] += 1
            else: bad.append(f[3])
    cnt["deals"] += 1
print(dict(cnt), "violations:", len(bad), bad[:3])
# share of random equal 42-card c=3 deals whose hand ends with a complete tail
rnd = random.Random(7); ok = 0; N = 200000
for _ in range(N):
    deck = list("JJJQQQKKKAAA" + "-" * 30); rnd.shuffle(deck); ok += tail_ok("".join(deck[:21]))
print(f"random 21-card hands (42-card c=3 pack) ending with X + pen(X) blanks: {100 * ok / N:.1f}%")

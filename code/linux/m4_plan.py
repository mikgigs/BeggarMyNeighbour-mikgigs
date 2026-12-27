"""Cost of the minimal-hand search with smallest hand m=4 at N cards (c=3), using Lemmas 1-3 to list the small hands:
a 4-card cycle hand ends in J-, Q--, K--- (or is ---- = all blanks, impossible) -> ??J- (25), ?Q-- (5), K--- (1).
Big hand ends in J-, Q--, K---, A----. Dead-prefix share by squeeze.explore (minhand rules), depth D.
Usage: python3 m4_plan.py N DEPTH"""
import sys, itertools
from multiprocessing import Pool
from squeeze import part_counts, size, explore
N, D = int(sys.argv[1]), int(sys.argv[2]); pack = "JJJQQQKKKAAA"
smalls = ["".join(p) + "J-" for p in itertools.product("-JQKA", repeat=2)] + [c + "Q--" for c in "-JQKA"] + ["K---"]
tot = left = 0; parts = 0
def one(st):
    S, T = st; cnt, L = part_counts(N, pack, S, T)
    if min(cnt.values()) < 0: return 0, 0
    n = size(cnt, L); dead = sum(explore((S, cnt, L, D, True, c))[0] for c in cnt if cnt[c])
    return n, n * (1 - float(dead))
with Pool(8) as p:
    for n, l in p.map(one, [(S, T) for S in smalls for T in ("J-", "Q--", "K---", "A----")]):
        if n: tot += n; left += l; parts += 1
print(f"N={N}, smallest hand 4: {len(smalls)} small hands, {parts} parts, {tot:.3g} positions, {left:.3g} after dead prefixes (depth {D})")

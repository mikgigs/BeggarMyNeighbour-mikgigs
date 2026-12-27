"""GPU-work saving of dead-prefix skipping (depth D, proved) + canonical junction stop (proved), on random positions.
Work = cards played + a fixed overhead per enumerated position (index decode), OVH cards. Usage: python3 combined_test.py N PACK S T SAMPLES D OVH"""
import sys, random, os
from multiprocessing import Pool
from canon_prune_test import play
from squeeze import judge
def job(a):
    seed, ns, N, pack, S, T, D, ovh = a; rnd = random.Random(seed); rest = list(pack)
    for ch in S + T:
        if ch != "-": rest.remove(ch)
    L = N - len(S) - len(T); A = B = C = 0
    for _ in range(ns):
        body = rest + ["-"] * (L - len(rest)); rnd.shuffle(body); big = "".join(body) + T
        a = play(big, S, 20000, False)[1]; b = play(big, S, 20000, True)[1]
        dead = judge(S, big[:D], True) == "dead"
        A += a + ovh; B += b + ovh; C += 0 if dead else b + ovh
    return A, B, C
N, pack, S, T, ns, D, ovh = int(sys.argv[1]), sys.argv[2], sys.argv[3], sys.argv[4], int(sys.argv[5]), int(sys.argv[6]), int(sys.argv[7])
with Pool(8) as p: r = p.map(job, [(i, ns // 8, N, pack, S, T, D, ovh) for i in range(8)])
A, B, C = (sum(x[i] for x in r) for i in range(3))
print(f"{S}/{T}: work left with canonical stop {100*B/A:.1f}%, with canonical + dead prefixes (depth {D}) {100*C/A:.1f}%  (overhead {ovh} cards/position)")

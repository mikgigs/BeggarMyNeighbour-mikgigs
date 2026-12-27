"""GPU lane utilisation: a warp of 32 lanes runs as long as its longest game. Utilisation = mean / max game length per
warp. Compare one position per lane (v4) with K positions per lane run back to back. Live positions, v4 rules.
Usage: python3 warp_util.py N PACK S T WARPS"""
import sys, random
from squeeze import judge
from canon_prune_test import play
N, pack, S, T, W = int(sys.argv[1]), sys.argv[2], sys.argv[3], sys.argv[4], int(sys.argv[5])
rnd = random.Random(3); rest = list(pack)
for ch in S + T:
    if ch != "-": rest.remove(ch)
L = N - len(S) - len(T); lens = []
while len(lens) < W * 32:
    body = rest + ["-"] * (L - len(rest)); rnd.shuffle(body); big = "".join(body) + T
    if judge(S, big[:12], True) == "dead": continue
    lens.append(play(big, S, 20000, True)[1])
for K in (1, 4, 16, 64):
    tot = mx = 0
    for w in range(0, len(lens) - 32 * K + 1, 32 * K):
        lanes = [sum(lens[w + l * K: w + (l + 1) * K]) for l in range(32)]
        tot += sum(lanes); mx += 32 * max(lanes)
    print(f"{S}/{T}: {K:2} positions per lane -> lane utilisation {100 * tot / mx:.0f}%")

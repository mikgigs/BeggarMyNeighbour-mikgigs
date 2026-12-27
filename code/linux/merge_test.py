"""Do game paths from different start positions merge? For states visited along random live junction games, count how
many predecessor positions each has (reach_pred.pred, exact). In-degree ~1 everywhere = paths never merge (no
memoisation gain); in-degree >> 1 = many starts funnel into the same states.
Usage: python3 merge_test.py N PACK S T SAMPLES"""
import sys, random, collections
from squeeze import judge
from reach_pred import pred
from cycles import trick
N, pack, S, T, ns = int(sys.argv[1]), sys.argv[2], sys.argv[3], sys.argv[4], int(sys.argv[5])
rest = list(pack)
for ch in S + T:
    if ch != "-": rest.remove(ch)
rnd = random.Random(7); L = N - len(S) - len(T); deg = collections.defaultdict(list); n = 0
while n < ns:
    body = rest + ["-"] * (L - len(rest)); rnd.shuffle(body); big = "".join(body) + T
    if judge(S, big[:12], True) == "dead": continue
    n += 1; st = (big, S, 0)
    for t in range(1, 41):
        st = trick(*st)
        if st is None or min(len(st[0]), len(st[1])) < len(S): break
        if t in (1, 2, 5, 10, 20, 40): deg[t].append(len(pred(st)))
for t in sorted(deg):
    v = deg[t]; print(f"trick {t:2}: {len(v)} states, mean predecessors {sum(v) / len(v):.2f}, share with >=2: {100 * sum(x >= 2 for x in v) / len(v):.0f}%, max {max(v)}")

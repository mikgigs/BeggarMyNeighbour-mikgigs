"""How many START positions of a part (small hand S, big hand ends with T, big leads) lead into the same state?
For a state at trick t of a random live game, search backwards up to t tricks over states whose hands stay >= m
and count ancestors that are starts of the part. Count 1 = only its own start (no merging).
Usage: python3 merge_starts.py N PACK S T SAMPLES"""
import sys, random
from squeeze import judge
from reach_pred import pred
from cycles import trick
N, pack, S, T, ns = int(sys.argv[1]), sys.argv[2], sys.argv[3], sys.argv[4], int(sys.argv[5])
m = len(S); rest = list(pack)
for ch in S + T:
    if ch != "-": rest.remove(ch)
rnd = random.Random(8); L = N - len(S) - len(T)
def is_start(st):
    a, b, p = st; big, small = (a, b) if p == 0 else (b, a)
    return small == S and big.endswith(T)
for t in (2, 4, 6, 8):
    counts = []; n = 0
    while n < ns:
        body = rest + ["-"] * (L - len(rest)); rnd.shuffle(body); big = "".join(body) + T
        if judge(S, big[:12], True) == "dead": continue
        st = (big, S, 0); ok = True
        for _ in range(t):
            st = trick(*st)
            if st is None or min(len(st[0]), len(st[1])) < m: ok = False; break
        if not ok: continue
        n += 1; level = {st}; starts = set()
        for d in range(t):
            nxt = set()
            for x in level:
                for y in pred(x):
                    if min(len(y[0]), len(y[1])) >= m: nxt.add(y)
            level = nxt
            starts |= {y for y in level if is_start(y)}
            if len(level) > 200000: break
        counts.append(len(starts))
    print(f"state after {t} tricks: start positions of the part leading into it: mean {sum(counts) / len(counts):.2f}, max {max(counts)} ({len(counts)} states)")

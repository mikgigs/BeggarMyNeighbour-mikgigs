"""Live big-hand prefixes for one minimal-hand part (LEMMAS.md, Lemma 5 extended): DFS over prefixes up to DEPTH cards,
dropping every prefix that is provably dead (squeeze.judge with minhand=True). Output for minhand_enum4:
first line 'N PACK SMALL TAIL L DEPTH', then one live prefix per line.
Usage: python3 gen_prefixes.py N PACK SMALL TAIL DEPTH OUT"""
import sys
from squeeze import judge, part_counts

N, pack, S, T, D, out = int(sys.argv[1]), sys.argv[2], sys.argv[3], sys.argv[4], int(sys.argv[5]), sys.argv[6]
cnt, L = part_counts(N, pack, S, T)
if min(cnt.values()) < 0: print("impossible"); sys.exit()
D = min(D, L)
live = []; stack = [("", dict(cnt))]
while stack:
    p, c = stack.pop()
    if p:
        r = judge(S, p, True)
        if r == "dead": continue
        if r == "open" or len(p) >= D: live.append(p); continue
    for ch, k in c.items():
        if k: stack.append((p + ch, dict(c, **{ch: k - 1})))
live.sort()
with open(out, "w") as f:
    f.write(f"{N} {pack} {S} {T} {L} {D}\n")
    for p in live: f.write(p + "\n")
print(f"{S}/{T} N={N}: {len(live)} live prefixes (depth {D})")

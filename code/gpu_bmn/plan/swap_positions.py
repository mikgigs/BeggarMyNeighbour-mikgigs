"""Swap search from the positions inside the hand-22 cycles, the search that found Cycle B.

Usage: swap_positions.py write OUT         writes every position of those cycles, with the player to move first
       swap_positions.py check KEPT NEW    reports the kept loops and writes the new ones reaching hand 18 or more
"""
import collections
import sys

sys.path.insert(0, "gpu_bmn")
import process_skeleton as ps  # noqa: E402

T = str.maketrans("KA", "HH")


def key(st):
    return min((a.translate(T), b.translate(T)) for a, b in (ps.norm(s) for s in st))


def loops(path):
    out = {}
    for line in open(path):
        for w in line.split():
            if "/" in w:
                x, y = ps.real_deck(w).split("/")
                st = ps.loop_of((x, y, 0))
                if st:
                    out.setdefault(key(st), st)
    return out


if sys.argv[1] == "write":
    cyc = loops("gpu_bmn/plan/t7d_52.infinite.txt")
    n = 0
    with open(sys.argv[2], "w", newline="\n") as o:
        for st in cyc.values():
            for a, b, p in st:
                o.write((a + "/" + b if p == 0 else b + "/" + a) + "\n")
                n += 1
    print("cycles", len(cyc), "positions", n)
else:
    known = loops("gpu_bmn/blocksolve_c4_52.infinite.txt")
    known.update(loops("gpu_bmn/plan/small52_48.infinite.txt"))
    found = loops(sys.argv[2])
    close = lambda st: max(min(len(s[0]), len(s[1])) for s in st)
    print("kept cycles", len(found), "by closest hand", sorted(collections.Counter(close(s) for s in found.values()).items()))
    new = {k: s for k, s in found.items() if k not in known and close(s) >= 18}
    print("new at hand 18+:", len(new), "by tricks", sorted(collections.Counter(len(s) for s in new.values()).items()), "smallest hand", sorted(collections.Counter(min(min(len(q[0]), len(q[1])) for q in s) for s in new.values()).items()))
    with open(sys.argv[3], "w") as o:
        for s in new.values():
            a, b, p = s[0]
            o.write((a + "/" + b if p == 0 else b + "/" + a) + "\n")

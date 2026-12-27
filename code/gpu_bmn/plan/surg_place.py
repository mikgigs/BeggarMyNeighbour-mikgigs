"""Cycle surgery with rank re-placement: the edited positions, before and after expand_ranks.

Usage: surg_place.py gen COURTS Z OUT SRC...      every position of every known cycle at the sizes SRC (each Z - 2 or Z + 2),
                                                 with two blanks inserted or removed in every way, one per line
       surg_place.py keep Z IN OUT              the distinct cycles among the looping placements IN whose closest hand is at
                                                 least Z/2 - 8 (SURG_LIMIT overrides), written as "x/y n" for rewind_full.py
"""
import collections, os, sys
sys.path.insert(0, "gpu_bmn"); sys.path.insert(0, "gpu_bmn/plan")
import process_skeleton as ps
from cycle_surgery import edits, key


def gen():
    courts, z, out = sys.argv[2], int(sys.argv[3]), sys.argv[4]
    srcs = {a for a in sys.argv[5:]}
    cycles = {}
    for l in open("ALL_INFINITE_DECKS_MASTER.txt"):
        w = l.split()
        if len(w) > 3 and w[0] == courts and w[1] in srcs and "/" in w[3]:
            x, y = w[3].split("/"); st = ps.loop_of((x, y, 0))
            if st:
                cycles.setdefault(key(st), st)
    seen = set()
    with open(out, "w") as f:
        for st in cycles.values():
            for s in st:
                x, y = ps.norm(s)
                for nx, ny in edits(x, y, z - len(x) - len(y)):
                    if nx and ny and (nx, ny) not in seen:
                        seen.add((nx, ny)); f.write(f"{nx}/{ny}\n")
    print(f"{len(cycles)} source cycles, {len(seen):,} edited positions")


def keep():
    z, src, out = int(sys.argv[2]), sys.argv[3], sys.argv[4]
    limit = int(os.environ.get("SURG_LIMIT", z // 2 - 8))
    found = {}
    n = 0
    for l in open(src):
        w = l.split()
        if not w or "/" not in w[0]:
            continue
        n += 1
        x, y = w[0].split("/"); st = ps.loop_of((x, y, 0))
        if st and len(st[0][0]) + len(st[0][1]) == z and max(min(len(s[0]), len(s[1])) for s in st) >= limit:
            found.setdefault(key(st), len(st))
    with open(out, "w") as f:
        for (a, b), m in found.items():
            f.write(f"{a}/{b} {m}\n")
    print(f"{n:,} looping placements, {len(found)} cycles at size {z} with closest hand >= {limit}, by length "
          f"{sorted(collections.Counter(found.values()).items())}")


if __name__ == "__main__":
    {"gen": gen, "keep": keep}[sys.argv[1]]()

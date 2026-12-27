"""Reports one freed-block case (make_d1.py layouts): control found or not, and any cycle not known from the solver or the piece searches.

Usage: d1_check.py HITS LABEL
"""
import collections
import glob
import sys

sys.path.insert(0, "gpu_bmn")
import process_skeleton as ps  # noqa: E402

T = str.maketrans("KA", "HH")


def key(st):
    return min((a.translate(T), b.translate(T)) for a, b in (ps.norm(s) for s in st))


def cycles(path):
    out = {}
    for line in open(path):
        for w in line.split():
            if "/" in w:
                x, y = ps.real_deck(w).split("/")
                st = ps.loop_of((x, y, 0))
                if st:
                    out.setdefault(key(st), st)
    return out


known = cycles("gpu_bmn/blocksolve_c4_52.infinite.txt")
for f in glob.glob("gpu_bmn/piece52*_hits.infinite.txt") + glob.glob("gpu_bmn/lift52_r3.hits.txt"):
    known.update(cycles(f))
ad = {}
for n in "ABCD":
    x, y = open(f"arxiv_draft/deals_cycle_{n}.txt").readline().strip().split("/")
    ad[key(ps.loop_of((x, y, 0)))] = n
found = cycles(sys.argv[1])
new = {k: v for k, v in found.items() if k not in known}
close = collections.Counter(max(min(len(s[0]), len(s[1])) for s in v) for v in new.values())
print(f"{sys.argv[2]}: hits {sum(1 for l in open(sys.argv[1]) if l.strip())}, cycles {len(found)}, A-D found {sorted(ad[k] for k in found if k in ad)}, "
      f"NEW {len(new)}, new by closest hand {sorted(close.items())}, new by tricks {sorted(collections.Counter(len(v) for v in new.values()).items())}")
for v in list(new.values())[:5]:
    print(f"  new {len(v)} tricks, closest {max(min(len(s[0]), len(s[1])) for s in v)}: {v[0][0]}/{v[0][1]} {v[0][2]}")

"""Keep one long block of a reachable cycle, and try every layout of the other cards, the search that found Cycles C and D.

The block's front cards keep their blanks and courts, the rest of the big hand gets all layouts with the same number of
courts, and the small hand stays X-. Cases with the same block layout are written once.
"""
import glob
import itertools
import os

seen = {}
for path in sorted(glob.glob("gpu_bmn/plan/d2_[ABCD]_[ac].txt*")):
    lines = [l.strip() for l in open(path)]
    hand = lines[0].split("/")[0]
    k = max(i for l in lines[1:] for i, (p, q) in enumerate(zip(l, hand)) if p != q) + 1
    label = os.path.basename(path).split(".")[0].replace("d2_", "")
    seen.setdefault(hand[:k], []).append(label)
for front, labels in seen.items():
    rest = 50 - len(front)
    courts = 15 - front.count("X")
    name = "gpu_bmn/plan/d3_" + labels[0] + ".txt"
    n = 0
    with open(name, "w", newline="\n") as o:
        for places in itertools.combinations(range(rest), courts):
            r = ["-"] * rest
            for p in places:
                r[p] = "X"
            o.write(front + "".join(r) + "/X-\n")
            n += 1
    print(name, "same block in", labels, "front", len(front), "front courts", front.count("X"), "rest", rest, "layouts", n, "games", n * 63063000)

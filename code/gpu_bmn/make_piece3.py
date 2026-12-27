"""Layouts with Casella's balancing piece at other places in the 50-card hand. Small hand stays X-."""
import itertools

piece = "".join("X" if c != "-" else "-" for c in "--------K---------Q-Q-K---Q-KAQJ-")
short = "--X"


def free(n, k):
    for pos in itertools.combinations(range(n), k):
        a = ["-"] * n
        for i in pos:
            a[i] = "X"
        yield "".join(a)


old = {f + piece for f in free(17, 6)}
out = set()
for f in free(17, 6):
    out.add(piece + f)
for f in free(14, 5):
    out.add(short + piece + f)
    out.add(f + piece + short)
out -= old
assert all(len(d) == 50 and d.count("X") == 15 for d in out)
with open("gpu_bmn/layouts52_piece3.txt", "w", newline="\n") as o:
    for d in sorted(out):
        o.write(d + "/X-\n")
print("layouts", len(out), "positions", len(out) * 63063000)

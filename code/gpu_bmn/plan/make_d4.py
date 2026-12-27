"""Writes all layouts of a big hand that opens with a given piece: make_d4.py FRONT OUT [HAND [COURTS]], HAND 50 and COURTS 4 by default. The small hand stays X-."""
import itertools
import sys

front, out = sys.argv[1], sys.argv[2]
head = "".join("-" if c == "-" else "X" for c in front)
rest = (int(sys.argv[3]) if len(sys.argv) > 3 else 50) - len(front)
courts = (int(sys.argv[4]) * 4 - 1 if len(sys.argv) > 4 else 15) - sum(c != "-" for c in front)
n = 0
with open(out, "w", newline="\n") as o:
    for places in itertools.combinations(range(rest), courts):
        r = ["-"] * rest
        for p in places:
            r[p] = "X"
        o.write(head + "".join(r) + "/X-\n")
        n += 1
print(front, "rest", rest, "courts", courts, "layouts", n)

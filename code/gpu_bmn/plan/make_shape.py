"""Layouts with bunched courts: the Q, K and A cards anywhere in the first cards, then three Jacks and one blank, and the small hand X-.
Usage: make_shape.py SIZE OUT A,B [A,B ...]   A and B are the blanks between the Jacks."""
import itertools
import sys

size, out = int(sys.argv[1]), sys.argv[2]
hand = size - 2
n = 0
with open(out, "w", newline="\n") as o:
    for pair in sys.argv[3:]:
        a, b = map(int, pair.split(","))
        slots = hand - a - b - 4
        tail = "X" + "-" * a + "X" + "-" * b + "X-"
        for places in itertools.combinations(range(slots), 12):
            r = ["-"] * slots
            for p in places:
                r[p] = "X"
            o.write("".join(r) + tail + "/X-\n")
            n += 1
print(pair, "slots", slots, "layouts", n, "games", n * 34650)

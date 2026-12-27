"""Writes the words next to the long block words: each place holding Q or H in a known word may hold J, Q or H. Usage: make_similar.py OUT"""
import itertools
import sys

known = ["1000100 JJJJHHJ", "1000100 JJJJHQJ", "100100 JJJHHJ", "100100 JJJQQJ", "10000100 JJJQJHHJ", "100010000 JJJJQHQHJ"]
out = {"11 JJ", "101 JJJ", "1001 JJJJ"}
for word in known:
    ch, courts = word.split()
    free = [i for i, c in enumerate(courts) if c != "J"]
    for pick in itertools.product("JQH", repeat=len(free)):
        c = list(courts)
        for i, p in zip(free, pick):
            c[i] = p
        out.add(ch + " " + "".join(c))
with open(sys.argv[1], "w", newline="\n") as o:
    for w in sorted(out):
        o.write(w + "\n")
print(len(out))

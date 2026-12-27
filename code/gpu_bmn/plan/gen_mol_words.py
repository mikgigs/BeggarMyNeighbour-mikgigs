"""Generated block dictionary for the unit ("molecule") search.

Every block in the repeating units of the known cycles has at most two winner changes: bits 1 0^a 1 0^b,
starts JJJ and ends J (short blocks 11 JJ, 101 JJJ, 101 JJH). This writes every such word up to MAXLEN tricks,
with each J/Q/H in between.  Usage: gen_mol_words.py MAXLEN OUT
"""
import itertools, sys
maxlen, out = int(sys.argv[1]), sys.argv[2]
words = {("11", "JJ"), ("101", "JJJ"), ("101", "JJH")}
for L in range(4, maxlen + 1):
    for a in range(0, L - 1):
        bits = "1" + "0" * a + "1" + "0" * (L - 2 - a)
        for mid in itertools.product("JQH", repeat=L - 4):
            words.add((bits, "JJJ" + "".join(mid) + "J"))
with open(out, "w") as f:
    for b, c in sorted(words, key=lambda w: (len(w[0]), w)):
        f.write(f"{b} {c}\n")
print(len(words), "words up to", maxlen, "tricks")

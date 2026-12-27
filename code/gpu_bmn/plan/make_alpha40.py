"""The 500 words plus variants of the new size 40 long word 100001000 JJJHJHQQJ: 8 to 10 tricks, two winner changes, courts JJJ...J with J, Q or H between."""
import itertools

words = {tuple(l.split()) for l in open("gpu_bmn/plan/alpha_c3_500.txt") if l.strip()}
n = len(words)
for L in (8, 9, 10):
    for a in range(2, L - 2):
        bits = "1" + "0" * a + "1" + "0" * (L - a - 2)
        for mid in itertools.product("JQH", repeat=L - 4):
            words.add((bits, "JJJ" + "".join(mid) + "J"))
with open("gpu_bmn/plan/alpha_c3_40.txt", "w", newline="\n") as o:
    for b, c in sorted(words, key=lambda w: (len(w[0]), w)):
        o.write(b + " " + c + "\n")
print("words", n, "->", len(words), ("100001000", "JJJHJHQQJ") in words)

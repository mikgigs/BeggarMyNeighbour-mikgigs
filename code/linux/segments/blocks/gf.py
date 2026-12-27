import sys, collections, math
from fractions import Fraction
# pool: block period
P = [(l.split()[0], int(l.split()[1])) for l in open(sys.argv[1])]
W = (3, 4, 4, 4, 49)
def wt(s): return (s.count('J'), s.count('Q'), s.count('K'), s.count('A'), len(s))
def F(d):  # GF of blocks whose period divides d
    c = collections.Counter()
    for s, p in P:
        if d % p == 0: c[wt(s)] += 1
    return c
def mul(a, b):
    c = collections.Counter()
    for u, x in a.items():
        for v, y in b.items():
            w = tuple(i + j for i, j in zip(u, v))
            if all(i <= j for i, j in zip(w, W)): c[w] += x * y
    return c
tot = 0; fix = {}
for d in (1, 2, 3, 4, 6, 12):
    f = F(d); fix[d] = mul(mul(f, f), f)[W]
for m in range(12):
    tot += fix[math.gcd(m, 12)]
print('Fix(T^d)-triples by d:', fix)
print('cycles = (1/36) * sum =', Fraction(tot, 36))

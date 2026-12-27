import sys, random, math
from multiprocessing import Pool
from lazy_tree import probe
n, c, P = int(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3])
def w(seed):
    rng = random.Random(seed); N = L = W = 0
    for _ in range(P // 24): a, b, x, _ = probe(n, c, 20000, rng); N += a; L += b; W += x
    return N, L, W
with Pool(24) as p: r = p.map(w, range(24))
k = (P // 24) * 24
N = sum(x[0] for x in r) / k; L = sum(x[1] for x in r) / k; W = sum(x[2] for x in r) / k
# spread between the 24 batches, as a rough error bar
import statistics
bat = [x[2] / (P // 24) for x in r]
deals = math.comb(n, 4*c) * math.factorial(4*c) // math.factorial(c)**4
print(f"n={n} c={c} deals={deals:.3g} est nodes={N:.3g} leaves={L:.3g} cards-in-tree={W:.3g} (batch spread of cards {min(bat):.2g}..{max(bat):.2g})", flush=True)

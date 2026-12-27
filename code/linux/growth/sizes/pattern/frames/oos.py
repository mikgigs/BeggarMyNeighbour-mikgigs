"""Out-of-sample test of the ceiling rule on the 57 other packs of the bank (rules were derived on the full pack only).
Per cycle: M = largest smaller hand, gap = n/2 - M (n even), reach label from the bank. Prediction: gap >= 9 -> never reach."""
import gzip, glob, collections, random, sys
sys.path.insert(0, './code/linux/growth')
from fill_new import ps
from multiprocessing import Pool
def one(x):
    pack, n, key, r = x; a, b = key.split('/'); st = ps.loop_of((a, b, 0)) or ps.loop_of((a, b, 1))
    if not st: return None
    return pack, n, n // 2 - max(min(len(t[0]), len(t[1])) for t in st), r
by = collections.defaultdict(lambda: {'yes': [], 'no': []})
for f in sorted(glob.glob('./results/cycle_bank/bank_*.txt.gz')):
    for l in gzip.open(f, 'rt'):
        w = l.split()
        if l[0] == '#' or len(w) < 5 or w[1] == 'AAAAJJJJKKKKQQQQ' or int(w[2]) % 2 or w[4] not in ('yes', 'no'): continue
        by[w[1]][w[4]].append((w[1], int(w[2]), w[0], w[4] == 'yes'))
random.seed(3); todo = []
for p, d in by.items():
    todo += random.sample(d['yes'], min(300, len(d['yes']))) + random.sample(d['no'], min(300, len(d['no'])))
print(len(by), 'packs,', len(todo), 'cycles', flush=True)
c = collections.Counter(); worst = collections.defaultdict(int)
with Pool(10) as pool:
    for y in pool.imap_unordered(one, todo, chunksize=16):
        if not y: continue
        pack, n, g, r = y; c[(min(g, 12), r)] += 1
        if r: worst[pack] = max(worst[pack], g)
print('gap n/2-M : reachable / unreachable')
for g in sorted({k for k, _ in c}): print(f'  {g:3d}{"+" if g == 12 else " "}: {c[(g, True)]:5d} / {c[(g, False)]:5d}')
print('largest gap of a reachable cycle, per pack (top 10):', sorted(worst.items(), key=lambda t: -t[1])[:10])

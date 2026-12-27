"""Split full-pack cycles into front and engine at the J- state (smaller hand J-, bigger hand B leads).
front = the cards of B used by the climb (eaten while the smaller hand wins) plus B's cards in the trick that ends it;
engine = the rest of B. Output modules/split.tsv: n, reach, front, engine (one line per cycle with a J- state)."""
import gzip, glob, sys, os, random, collections, time
sys.path.insert(0, './code/linux/growth')
from fill_new import ps
from multiprocessing import Pool
PEN = {'-': 0, 'J': 1, 'Q': 2, 'K': 3, 'A': 4}
O = os.path.dirname(os.path.abspath(__file__)) + '/modules/'; os.makedirs(O, exist_ok=True)
def trick(h, p):
    pile = []; battle, tp = False, 1
    while tp > 0 and h[p]:
        c = h[p].pop(0); pile.append(c)
        if c == '-':
            if battle: tp -= 1
            else: p ^= 1
        else: battle, tp = True, PEN[c]; p ^= 1
    return pile, p ^ 1
def split(x):
    n, key, r = x; a, b = key.split('/')
    st = ps.loop_of((a, b, 0)) or ps.loop_of((a, b, 1))
    if not st: return None
    for s0 in st:
        for H in (0, 1):
            if s0[H] == 'J-' and s0[2] != H:
                B = s0[1 - H]; h = [list(B), list('J-')]; p = 0; used = 0
                while True:
                    b0 = len(h[0]); pile, w = trick(h, p)
                    if w == 0:
                        used += b0 - len(h[0]); break
                    h[1] += pile; p = 1; used += b0 - len(h[0])
                    if used >= len(B): return None
                return n, r, B[:used], B[used:]
    return None
if __name__ == '__main__':
    todo = []; per = collections.defaultdict(list)
    for f in sorted(glob.glob('./results/cycle_bank/bank_*.txt.gz')):
        for l in gzip.open(f, 'rt'):
            w = l.split()
            if len(w) > 4 and w[1] == 'AAAAJJJJKKKKQQQQ' and int(w[2]) % 2 == 0 and int(w[2]) >= 30:
                per[int(w[2])].append((int(w[2]), w[0], w[4]))
    random.seed(9)
    for n, v in per.items():
        if n < 44 and len(v) > 50000:
            yes = [x for x in v if x[2] == 'yes']; no = [x for x in v if x[2] != 'yes']
            v = random.sample(yes, min(25000, len(yes))) + random.sample(no, min(50000 - min(25000, len(yes)), len(no)))
        todo += v
    print(len(todo), 'cycles to split', flush=True); t0 = time.time(); k = 0; got = 0
    with Pool(10) as pool, open(O + 'split.tsv', 'w') as f:
        for y in pool.imap_unordered(split, todo, chunksize=256):
            k += 1
            if y: got += 1; f.write('\t'.join(map(str, y)) + '\n')
            if k % 200000 == 0: print(f'{k}/{len(todo)} split {got}, ETA {(time.time()-t0)/k*(len(todo)-k)/60:.1f} min', flush=True)
    print('done', got, 'of', len(todo), flush=True)

"""Classify engmut/cycles.tsv: skeleton of each cycle -> court word -> known pattern (patterns_all.tsv) or NEW.
Output engmut/new_patterns.tsv (word, sizes, cycles, example key) and the summary in engmut/LOG.txt."""
import sys, collections, time, io, contextlib
sys.path.insert(0, './code/linux/skeletons')
with contextlib.redirect_stdout(io.StringIO()):
    exec(open('cen_win.py').read().split('def log')[0].replace("os.makedirs(O, exist_ok=True); ", ""))
from multiprocessing import Pool
O = sys.argv[1] if len(sys.argv) > 1 else 'engmut/'
def log(*a):
    s = time.strftime('%H:%M:%S ') + ' '.join(map(str, a)); print(s, flush=True); open(O + 'LOG.txt', 'a').write(s + '\n')
PATS = [l.split('\t')[0] for l in open(R + 'code/linux/growth/sizes/pattern/complete/patterns_all.tsv') if l[0] != '#' and '\t' in l]
def known(w):
    for p in PATS:
        if len(p) == len(w) and all(a == '*' or a == b for a, b in zip(p, w)): return p
    return None
def one(l):
    n, k, B = l.rstrip('\n').split('\t')
    try:
        with contextlib.redirect_stdout(io.StringIO()): kk, s = cb.skel_of(k)
    except Exception: return None
    return (int(n), k, s) if s else None
if __name__ == '__main__':
    L = open(O + 'cycles.tsv').readlines(); log(f'classifying {len(L)} cycles'); res = []; t0 = time.time()
    with Pool(8) as pool:
        for i, y in enumerate(pool.imap_unordered(one, L, chunksize=64)):
            if y: res.append(y)
            if (i + 1) % 50000 == 0: log(f'{i + 1}/{len(L)}, ETA {(time.time() - t0) / (i + 1) * (len(L) - i - 1) / 60:.1f} min')
    words = collections.defaultdict(list)
    for n, k, s in res: words[s.replace('-', '')].append((n, k, s))
    kp = {w: known(w) for w in words}; new = {w: v for w, v in words.items() if kp[w] is None}
    hit = collections.Counter(kp[w] for w in words if kp[w])
    log(f'{len(res)} cycles with a skeleton; {len(words)} court words; known patterns hit {len(hit)} of {len(PATS)}; NEW court words {len(new)}')
    with open(O + 'new_patterns.tsv', 'w') as f:
        for w, v in sorted(new.items(), key=lambda t: -max(x[0] for x in t[1])):
            ns = sorted({x[0] for x in v}); f.write(f'{w}\t{",".join(map(str, ns))}\t{len(v)}\t{v[0][2]}\t{v[0][1]}\n')
    log('NEW by max size', dict(sorted(collections.Counter(max(x[0] for x in v) for v in new.values()).items())))

"""T1: on bank cycles, (a) every Jack working (no free J in the skeleton), (b) second hand of the skeleton ends in J,
(c) block split. All 52-card full-pack cycles + up to 20,000 random cycles per other size. Progress in t1.log."""
import sys, gzip, glob, random, collections, time, io, contextlib
sys.path.insert(0, '/tmp/bmn_scratch')
from engmut_class import one
from multiprocessing import Pool
def log(s):
    s = time.strftime('%H:%M:%S ') + s; print(s, flush=True); open('blocks/t1.log', 'a').write(s + '\n')
def check(x):
    n, k, r = x; y = one(f'{n}\t{k}\tx\n')
    if not y: return n, r, None
    s = y[2].replace('-', ''); a, b = s.split('/')
    js = sum(c == 'J' for c in s); jfree = 4 - js
    return n, r, (jfree, b.endswith('J'), (a.count('J'), b.count('J')), s)
if __name__ == '__main__':
    by = collections.defaultdict(list)
    for f in sorted(glob.glob('./results/cycle_bank/bank_*.txt.gz')):
        for l in gzip.open(f, 'rt'):
            w = l.split()
            if len(w) > 4 and w[1] == 'AAAAJJJJKKKKQQQQ': by[int(w[2])].append((int(w[2]), w[0], w[4]))
    random.seed(11); todo = []
    for n, v in by.items(): todo += v if n == 52 else random.sample(v, min(20000, len(v)))
    log(f'{len(todo)} cycles to check ({len(by[52])} at 52)'); t0 = time.time()
    st = collections.Counter(); bad = collections.defaultdict(list)
    with Pool(8) as pool:
        for i, (n, r, z) in enumerate(pool.imap_unordered(check, todo, chunksize=256)):
            if z is None: st['no skeleton'] += 1
            else:
                jf, bj, sp, s = z
                st[('free J', jf)] += 1; st[('2nd ends J', bj)] += 1; st[('split', sp)] += 1
                if jf or not bj: bad[(n, jf, bj)].append(s)
            if (i + 1) % 100000 == 0: log(f'{i + 1}/{len(todo)}, ETA {(time.time() - t0) / (i + 1) * (len(todo) - i - 1) / 60:.1f} min')
    log('result ' + str(sorted(st.items(), key=str)))
    for k, v in sorted(bad.items()):
        c = collections.Counter(v); log(f'exceptions n={k[0]} freeJ={k[1]} 2nd-ends-J={k[2]}: {len(v)} cycles, patterns {c.most_common(4)}')

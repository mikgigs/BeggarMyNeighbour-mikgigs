import sys, subprocess, gzip, glob, collections, time
sys.path.insert(0, './code/linux/growth')
from fill_new import ps
from multiprocessing import Pool
def key(st): return '/'.join(min(((a, b) if p == 0 else (b, a)) for a, b, p in st))
def run(job):
    n, nb, sd = job
    r = subprocess.run(['nice', '-n', '10', './seedcyc', str(n), '20000000', str(sd), '-' * nb], capture_output=True, text=True)
    out = set()
    for l in r.stdout.split('\n'):
        if l:
            pos, p = l.split(); a, b = pos.split('/'); st = ps.loop_of((a, b, int(p)))
            if st: out.add((n, key(st), n // 2 - max(min(len(t[0]), len(t[1])) for t in st)))
    return n, nb, out
jobs = [(n, nb, sd) for n in (52, 50, 48) for nb in (n // 2 - 8, n // 2 - 6) for sd in (1, 2)]
bank = collections.defaultdict(set)
for f in sorted(glob.glob('./results/cycle_bank/bank_*.txt.gz')):
    for l in gzip.open(f, 'rt'):
        w = l.split()
        if len(w) > 4 and w[1] == 'AAAAJJJJKKKKQQQQ' and w[2] in ('48', '50', '52'): bank[int(w[2])].add(w[0])
t0 = time.time(); allc = set()
with Pool(8) as pool:
    for n, nb, out in pool.imap_unordered(run, jobs):
        allc |= out; new = [x for x in out if x[1] not in bank[n]]
        print(f'{time.time() - t0:4.0f}s n={n} front {nb} blanks: cycles {len(out)}, not in bank {len(new)}, gaps {sorted(collections.Counter(x[2] for x in out).items())}', flush=True)
new = sorted(x for x in allc if x[1] not in bank[x[0]])
open('blanks_new.txt', 'w').write(''.join(f'{n} {k} {g}\n' for n, k, g in new)); print('TOTAL', len(allc), 'new', len(new))

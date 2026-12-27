"""Round 0 at every full-pack size: one move (blank move, court move, court/blank swap, court/court swap) from every
bank cycle; new cycles verified (loop_of), rewound for deals (even sizes), written after each size."""
import sys, subprocess, time, collections, os
from multiprocessing import Pool
sys.path.insert(0, './code/gpu_bmn')
sys.path.insert(0, '/tmp/bmn_scratch')
import process_skeleton as ps
P = 'AAAAJJJJKKKKQQQQ'; R = './'; G = R + 'code/linux/growth/sizes/'
os.makedirs(G, exist_ok=True)
key = lambda st: min(((a, b) if p == 0 else (b, a)) for a, b, p in st)
def log(*a): print(time.strftime('%H:%M:%S'), *a, flush=True)
def kv(pos):
    a, b = pos.split('/'); st = ps.loop_of((a, b, 0))
    return (key(st), len(st)) if st and (a, b, 0) in st else None
def rw(k):
    n = len(k[0]) + len(k[1])
    if n % 2: return k, 'odd', '-'
    st = ps.loop_of((k[0], k[1], 0)); deals, complete = ps.rewind(st, n // 2, 300)
    return k, ('deal' if deals else ('no' if complete else 'open')), (sorted(deals)[0] if deals else '-')
extra = {52: R + 'code/linux/growth/ALL_NEW_52.txt'}
summary = []
with Pool(26) as pool:
    for N in [int(x) for x in sys.argv[1:]]:
        t0 = time.time()
        subprocess.run(f"zcat {R}results/cycle_bank/bank_0*.txt.gz | awk '$2==\"{P}\" && $3=={N} {{print $1}}' > mid/bank{N}.txt", shell=True)
        nb = sum(1 for _ in open(f'mid/bank{N}.txt'))
        subprocess.run(f'./insert5 15 1 {P} {N} 1 28 mid/a{N}.txt mid/bank{N}.txt > /dev/null 2> mid/a{N}.err', shell=True)
        old = set()
        if N in extra:
            old = set(tuple(l.split()[0].split('/')) for l in open(extra[N]) if not l.startswith('#'))
        cands = [l.split()[0] for l in open(f'mid/a{N}.txt')]
        fresh = {}
        for x in pool.imap_unordered(kv, cands, chunksize=16):
            if x and x[0] not in old and x[0] not in fresh: fresh[x[0]] = x[1]
        res = {}; reach = collections.Counter()
        for k, rr, d in pool.imap_unordered(rw, list(fresh), chunksize=4):
            res[k] = (fresh[k], rr, d); reach[rr] += 1
        with open(G + f'new_{N}.txt', 'w') as f:
            f.write('# key pack n tricks reach deal  (one move from a bank cycle; verified by loop_of; not in the 2026-11-20 bank)\n')
            for k, (t, rr, d) in sorted(res.items()): f.write(f'{k[0]}/{k[1]} {P} {N} {t} {rr} {d}\n')
        line = f'{N} cards: bank {nb}, new cycles {len(res)}, reach {dict(reach)}, {time.time() - t0:.0f} s'
        log(line); summary.append(line)
        with open(G + 'SUMMARY.txt', 'w') as f: f.write('\n'.join(summary) + '\n')
log('done')

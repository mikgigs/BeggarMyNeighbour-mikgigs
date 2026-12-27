"""Growth chain from the new infinite deals: insert 2 blanks (grow2 102) into every position of each frontier cycle,
keep children that lie on a cycle and are new (not in the bank, not in any earlier new file), rewind them (deal?).
Step 34->36 from the new 34-card deal cycles; 36->38 from all new 36-card deal cycles; from 38 on, the frontier is
every new cycle found by the previous step. Each step is written to sizes/new_N_grow.txt, logged in GROW.txt."""
import sys, subprocess, time, collections, glob
from multiprocessing import Pool
sys.path.insert(0, './code/gpu_bmn')
sys.path.insert(0, '/tmp/bmn_scratch')
import process_skeleton as ps
P = 'AAAAJJJJKKKKQQQQ'; R = './'; G = R + 'code/linux/growth/sizes/'
key = lambda st: min(((a, b) if p == 0 else (b, a)) for a, b, p in st)
def log(*a): print(time.strftime('%H:%M:%S'), *a, flush=True)
def kv(pos):
    a, b = pos.split('/'); st = ps.loop_of((a, b, 0))
    return (key(st), len(st)) if st and (a, b, 0) in st else None
def rw(k):
    n = len(k[0]) + len(k[1])
    st = ps.loop_of((k[0], k[1], 0)); deals, complete = ps.rewind(st, n // 2, 300)
    return k, ('deal' if deals else ('no' if complete else 'open')), (sorted(deals)[0] if deals else '-')
def extra(N):
    return ([R + 'code/linux/growth/new_36_round0.txt'] if N == 36 else []) + \
           ([R + 'code/linux/growth/ALL_NEW_52.txt'] if N == 52 else [])
def known_at(N):
    s = set()
    for fn in glob.glob(G + f'new_{N}*.txt') + extra(N):
        for l in open(fn):
            if not l.startswith('#'): s.add(tuple(l.split()[0].split('/')))
    return s
def deal_cycles(N):
    out = set()
    for fn in glob.glob(G + f'new_{N}*.txt') + extra(N):
        for l in open(fn):
            x = l.split()
            if not l.startswith('#') and len(x) > 4 and x[4] == 'deal': out.add(x[0])
    return sorted(out)
def absorb(pool, N, cands, parents):
    old = known_at(N); fresh = {}
    for x in pool.imap_unordered(kv, cands, chunksize=16):
        if x and x[0] not in old and x[0] not in fresh: fresh[x[0]] = x[1]
    log(f'{N}: {len(fresh)} new cycles, rewinding')
    res = {}; reach = collections.Counter()
    for k, rr, d in pool.imap_unordered(rw, list(fresh), chunksize=4):
        res[k] = (fresh[k], rr, d); reach[rr] += 1
    with open(G + f'new_{N}_grow.txt', 'w') as f:
        f.write(f'# key pack n tricks reach deal  (growth chain: 2 blanks inserted into a new {N - 2}-card cycle; verified by loop_of; not in the bank nor in earlier new files)\n')
        for k, (t, rr, d) in sorted(res.items()): f.write(f'{k[0]}/{k[1]} {P} {N} {t} {rr} {d}\n')
    line = f'grow {N - 2}->{N}: parents {parents}, candidates {len(cands)}, new cycles {len(res)}, reach {dict(reach)}'
    log(line)
    with open(G + 'GROW.txt', 'a') as f: f.write(time.strftime('%Y-%m-%d %H:%M ') + line + '\n')
    return res
def step(pool, N, frontier):
    with open(f'mid/gfront_{N}.txt', 'w') as f: f.write('\n'.join(frontier) + '\n')
    log(f'grow {N - 2}->{N}: {len(frontier)} parents')
    subprocess.run(f'./grow2 102 1 {P} {N} 100000 28 mid/g{N}.txt mid/gfront_{N}.txt > mid/g{N}.out 2> mid/g{N}.err', shell=True)
    return absorb(pool, N, [l.split()[0] for l in open(f'mid/g{N}.txt')], len(frontier))

with Pool(26) as pool:
    log('growth chain starts')
    step(pool, 36, deal_cycles(34))
    res = step(pool, 38, deal_cycles(36))
    for N in range(40, 53, 2):
        frontier = [f'{k[0]}/{k[1]}' for k in res]
        if not frontier: log(f'empty frontier before {N}; chain ends'); break
        res = step(pool, N, frontier)
log('growth chain done')

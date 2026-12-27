"""Same-size moves (all four) + closure on the full-pack bank at sizes given on the command line.
New cycles: loop_of check, key, rewind for deals (even sizes). Output mid/new_N.txt, log mid.log."""
import sys, subprocess, time, collections
from multiprocessing import Pool
sys.path.insert(0, './code/gpu_bmn')
import process_skeleton as ps
P = 'AAAAJJJJKKKKQQQQ'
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
with Pool(26) as pool:
    for N in map(int, sys.argv[1:]):
        subprocess.run(f"zcat ./results/cycle_bank/bank_0*.txt.gz | awk '$2==\"{P}\" && $3=={N} {{print $1}}' > mid/bank{N}.txt", shell=True)
        allk = {}; front_file = f'mid/bank{N}.txt'; maxpos = 1; rnd = 0; t0 = time.time()
        while rnd < 12:
            subprocess.run(f'./insert5 15 1 {P} {N} {maxpos} 28 mid/c{N}_{rnd}.txt {front_file} > /dev/null 2> mid/c{N}_{rnd}.err', shell=True)
            cands = [l.split()[0] for l in open(f'mid/c{N}_{rnd}.txt')]
            fresh = {}
            for x in pool.imap_unordered(kv, cands, chunksize=16):
                if x and x[0] not in allk and x[0] not in fresh: fresh[x[0]] = x[1]
            reach = collections.Counter()
            for k, rr, d in pool.imap_unordered(rw, list(fresh), chunksize=4):
                allk[k] = (fresh[k], rr, d, rnd); reach[rr] += 1
                if rr == 'deal': log('*** DEAL ***', N, f'{k[0]}/{k[1]}', d)
            log(f'{N} cards round {rnd}: candidates {len(cands)}, fresh {len(fresh)}, reach {dict(reach)}, total new {len(allk)}')
            with open(f'mid/new_{N}.txt', 'w') as f:
                for k, (t, rr, d, r) in sorted(allk.items()): f.write(f'{k[0]}/{k[1]} {P} {N} {t} {rr} {d} r{r}\n')
            if not fresh: break
            front_file = f'mid/front{N}.txt'; maxpos = 100000; rnd += 1
            with open(front_file, 'w') as f:
                for a, b in fresh: f.write(f'{a}/{b}\n')
        log(f'{N} cards DONE: {len(allk)} new cycles, reach {dict(collections.Counter(v[1] for v in allk.values()))}, {time.time() - t0:.0f} s')

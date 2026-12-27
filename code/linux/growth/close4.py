import sys, subprocess, time, collections
from multiprocessing import Pool
sys.path.insert(0, './code/gpu_bmn')
import process_skeleton as ps
P = 'AAAAJJJJKKKKQQQQ'; G = './code/linux/growth/'
key = lambda st: min(((a, b) if p == 0 else (b, a)) for a, b, p in st)
def log(*a): print(time.strftime('%H:%M:%S'), *a, flush=True)
def kv(pos):
    a, b = pos.split('/'); st = ps.loop_of((a, b, 0))
    return (key(st), len(st)) if st and (a, b, 0) in st else None
def rw(k):
    st = ps.loop_of((k[0], k[1], 0)); deals, complete = ps.rewind(st, 26, 300)
    return k, ('deal' if deals else ('no' if complete else 'open')), (sorted(deals)[0] if deals else '-')
allk = {}
for l in open(G + 'ALL_NEW_52.txt'):
    if not l.startswith('#'): x = l.split(); allk[tuple(x[0].split('/'))] = (x[3], 'no', '-', x[5])
for l in open('two_new52.txt'):
    x = l.split(); allk[tuple(x[0].split('/'))] = (x[3], x[4], x[5], x[6])
front = [k for k, v in allk.items() if v[3].startswith('cc_')]
log('start: all new so far', len(allk), 'frontier (from court/court swaps)', len(front))
with Pool(26) as pool:
    rnd = 0
    while front and rnd < 10:
        rnd += 1
        with open('c4front.txt', 'w') as f:
            for a, b in front: f.write(f'{a}/{b}\n')
        subprocess.run(f'./insert5 15 1 {P} 52 100000 28 c4_{rnd}.txt c4front.txt > /dev/null 2> c4_{rnd}.err', shell=True)
        cands = [l.split()[0] for l in open(f'c4_{rnd}.txt')]
        fresh = {}
        for x in pool.imap_unordered(kv, cands, chunksize=16):
            if x and x[0] not in allk and x[0] not in fresh: fresh[x[0]] = x[1]
        reach = collections.Counter()
        for k, rr, d in pool.imap_unordered(rw, list(fresh), chunksize=4):
            allk[k] = (fresh[k], rr, d, f'close4_r{rnd}'); reach[rr] += 1
            if rr == 'deal': log('*** DEAL ***', f'{k[0]}/{k[1]}', d)
        log(f'round {rnd} from {len(front)}: candidates {len(cands)}, fresh {len(fresh)}, reach {dict(reach)}, all new {len(allk)}')
        front = list(fresh)
        with open(G + 'ALL_NEW_52.txt', 'w') as f:
            f.write('# key pack n tricks reach deal source  (verified by loop_of, not in the 2026-11-20 bank, rewind run)\n')
            for k, (t, rr, d, s) in sorted(allk.items()): f.write(f'{k[0]}/{k[1]} {P} 52 {t} {rr} {d} {s}\n')
log('done')

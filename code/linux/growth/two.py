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
known = set(tuple(l.split()[0].split('/')) for l in open(G + 'ALL_NEW_52.txt') if not l.startswith('#'))
found = {}
def run(which, steps, maxpos, parents, tag, pool):
    t = time.time()
    r = subprocess.run(f'./insert5 {which} {steps} {P} 52 {maxpos} 28 {tag}.txt {parents} 2> {tag}.err', shell=True, capture_output=True, text=True)
    log(tag, r.stdout.strip(), '%.0f s' % (time.time() - t))
    cands = [l.split()[0] for l in open(f'{tag}.txt')]
    fresh = {}
    for x in pool.imap_unordered(kv, cands, chunksize=16):
        if x and x[0] not in known and x[0] not in found and x[0] not in fresh: fresh[x[0]] = x[1]
    reach = collections.Counter()
    for k, rr, d in pool.imap_unordered(rw, list(fresh), chunksize=4):
        found[k] = (fresh[k], rr, d, tag); reach[rr] += 1
        if rr == 'deal': log('*** DEAL ***', f'{k[0]}/{k[1]}', d)
    with open('two_new52.txt', 'w') as f:
        for k, (t_, rr, d, tg) in sorted(found.items()): f.write(f'{k[0]}/{k[1]} {P} 52 {t_} {rr} {d} {tg}\n')
    log(tag, 'beyond the 7,917: fresh', len(fresh), 'reach', dict(reach), 'total', len(found))
with Pool(26) as pool:
    with open('allnew_keys.txt', 'w') as f:
        for a, b in sorted(known): f.write(f'{a}/{b}\n')
    run(8, 1, 1, 'bank52keys.txt', 'cc_bank', pool)          # court/court swap from every bank cycle
    run(8, 1, 100000, 'allnew_keys.txt', 'cc_new', pool)     # and from all new cycles, all positions
    run(15, 2, 1, 'reach52.txt', 'two_reach', pool)          # two moves around the 258 reachable
log('done')

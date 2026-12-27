"""Tail generator (climb lemma): every full-pack cycle of the bank at size N with reach label REACH passes a state
'smaller hand J-, bigger hand leads'. Keep the first L cards of the bigger hand there, reshuffle the rest (seedcyc, C),
collect the cycles, drop those in the bank, rewind the new ones whose smaller hand comes within 8 of n/2, replay deals,
compare with the master list. Usage: tailgen.py N REACH(yes|no|all) L1,L2 GAMES WORKERS
Output tailgen/n<N>_<REACH>/: LOG.txt, new_cycles.txt, new_deals.txt (written as found)."""
import gzip, glob, sys, os, subprocess, collections, time
from multiprocessing import Pool
sys.path.insert(0, './code/linux/growth')
from fill_new import ps
N, RE, LS, G, W = int(sys.argv[1]), sys.argv[2], [int(x) for x in sys.argv[3].split(',')], sys.argv[4], int(sys.argv[5])
S = os.path.dirname(os.path.abspath(__file__)) + '/'; O = S + f'tailgen/n{N}_{RE}/'; os.makedirs(O, exist_ok=True)
def log(*a):
    s = time.strftime('%H:%M:%S ') + ' '.join(map(str, a)); print(s, flush=True); open(O + 'LOG.txt', 'a').write(s + '\n')
def key(st): return '/'.join(min(((a, b) if p == 0 else (b, a)) for a, b, p in st))
bank = set(); seeds_c = []
for f in sorted(glob.glob('./results/cycle_bank/bank_*.txt.gz')):
    for l in gzip.open(f, 'rt'):
        w = l.split()
        if len(w) > 4 and w[1] == 'AAAAJJJJKKKKQQQQ' and w[2] == str(N):
            bank.add(w[0])
            if RE == 'all' or w[4] == RE: seeds_c.append(w[0])
def seed_of(k):
    a, b = k.split('/'); st = ps.loop_of((a, b, 0)) or ps.loop_of((a, b, 1))
    if not st: return None, None
    for x, y, p in st:
        for H in (0, 1):
            if (x, y)[H] == 'J-' and p != H: return key(st), (x, y)[1 - H]
    return key(st), None
def gen(job):
    B, L, sd = job
    r = subprocess.run(['nice', '-n', '10', S + 'seedcyc', str(N), G, str(sd), B[:L]], capture_output=True, text=True)
    out = set()
    for l in r.stdout.split('\n'):
        if not l: continue
        pos, p = l.split(); a, b = pos.split('/'); st = ps.loop_of((a, b, int(p)))
        if st: out.add(key(st))
    return out
def deals(k):
    a, b = k.split('/'); st = ps.loop_of((a, b, 0)) or ps.loop_of((a, b, 1))
    gap = N // 2 - max(min(len(t[0]), len(t[1])) for t in st)
    if gap >= 9: return k, gap, []
    dl, complete = ps.rewind(st, N // 2, 300); out = []
    for d in dl:
        D = d[:N // 2] + '/' + d[N // 2:]; q = D.split('/')
        if ps.loop_of((q[0], q[1], 0)): out.append(D)
    return k, gap, out
if __name__ == '__main__':
    master = {l.split()[3] for l in gzip.open(f'./results/decks/c4_n{N}.txt.gz', 'rt') if l[0] != '#'}
    with Pool(W) as pool:
        sd = [b for k, b in pool.imap_unordered(seed_of, seeds_c, chunksize=64) if b]
        sd = sorted(set(sd)); log(f'n={N} {RE}: {len(seeds_c)} bank cycles, {len(sd)} distinct J- seeds; L={LS}; {G} games each')
        jobs = [(B, L, i) for i, B in enumerate(sd) for L in LS]; newc = set(); done = 0; t0 = time.time()
        fc = open(O + 'new_cycles.txt', 'a'); fd = open(O + 'new_deals.txt', 'a'); nd = 0
        for out in pool.imap_unordered(gen, jobs):
            done += 1
            for k in out - bank - newc: newc.add(k); fc.write(k + '\n'); fc.flush()
            if done % 50 == 0 or done == len(jobs):
                el = time.time() - t0; log(f'{done}/{len(jobs)} jobs, new cycles {len(newc)}, ETA {el / done * (len(jobs) - done) / 60:.1f} min')
        log(f'generation done: {len(newc)} cycles not in the bank; rewinding those within 8 of n/2')
        gaps = collections.Counter(); reach = 0
        for k, gap, dl in pool.imap_unordered(deals, sorted(newc)):
            gaps[min(gap, 9)] += 1; reach += bool(dl)
            for d in dl:
                if d not in master: master.add(d); nd += 1; fd.write(f'{N} {d} {k}\n'); fd.flush()
        log(f'gap counts {dict(sorted(gaps.items()))}; reachable new cycles {reach}; NEW deals {nd}')

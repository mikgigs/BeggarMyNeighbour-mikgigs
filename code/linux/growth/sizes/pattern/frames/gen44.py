import sys; sys.argv = ['x', '46', 'yes', '32', '1', '1']
exec(open('tailgen.py').read().split("if __name__")[0])
from multiprocessing import Pool
N2 = 44
bank44 = set(); seeds44 = []
for f in sorted(glob.glob('./results/cycle_bank/bank_*.txt.gz')):
    for l in gzip.open(f, 'rt'):
        w = l.split()
        if len(w) > 4 and w[1] == 'AAAAJJJJKKKKQQQQ' and w[2] == '44':
            bank44.add(w[0])
            if w[4] == 'yes': seeds44.append(w[0])
def run(job):
    F, U, sd, G = job
    args = ['nice', '-n', '10', S + 'seedcyc2', str(N2), G, str(sd), F or 'x'] + ([U] if U else [])
    r = subprocess.run(args, capture_output=True, text=True); out = set()
    for l in r.stdout.split('\n'):
        if l:
            pos, p = l.split(); a, b = pos.split('/'); st = ps.loop_of((a, b, int(p)))
            if st: out.add(key(st))
    return out
def deals44(k):
    a, b = k.split('/'); st = ps.loop_of((a, b, 0)) or ps.loop_of((a, b, 1))
    gap = 22 - max(min(len(t[0]), len(t[1])) for t in st)
    if gap >= 9: return k, gap, []
    dl, c = ps.rewind(st, 22, 300); out = []
    for d in dl:
        D = d[:22] + '/' + d[22:]; q = D.split('/')
        if ps.loop_of((q[0], q[1], 0)): out.append(D)
    return k, gap, out
t0 = time.time()
with Pool(8) as pool:
    s46 = sorted({b for k, b in pool.imap_unordered(seed_of, seeds_c, chunksize=32) if b})
    s44 = sorted({b for k, b in pool.imap_unordered(seed_of, seeds44, chunksize=32) if b})
    print(len(s44), 'J- seeds at 44;', len(s46), 'at 46', flush=True)
    jobs = [(B[:L], '', i, '300000') for i, B in enumerate(s44) for L in (26, 30, 34)]
    fr46 = collections.Counter(B[:-18] for B in s46)
    for f, c in fr46.most_common(12):
        f2 = f.replace('--', '', 1)            # two blanks fewer, from the leading run
        jobs += [(f2, '', 100 + j, '10000000') for j in range(2)]
    print(len(jobs), 'jobs', flush=True)
    found = set(); done = 0
    for out in pool.imap_unordered(run, jobs):
        found |= out; done += 1
        if done % 200 == 0 or done == len(jobs): print(f'{time.time()-t0:4.0f}s {done}/{len(jobs)} cycles {len(found)} not in bank {len(found - bank44)}', flush=True)
    new = sorted(found - bank44); open('gen44_new.txt', 'w').write('\n'.join(new) + '\n')
    master = {l.split()[3] for l in gzip.open('./results/decks/c4_n44.txt.gz', 'rt') if l[0] != '#'}
    nd = []; gaps = collections.Counter(); rc = 0
    for k, gap, dl in pool.imap_unordered(deals44, new):
        gaps[min(gap, 9)] += 1; rc += bool(dl); nd += [d for d in dl if d not in master]
    nd = sorted(set(nd)); open('gen44_deals.txt', 'w').write(''.join(f'44 {d}\n' for d in nd))
    print(f'new cycles {len(new)}, gaps {dict(sorted(gaps.items()))}, reachable {rc}, NEW DEALS {len(nd)}')

"""Play every compatible front x engine combination not seen in the bank (plus a sanity sample of seen pairs).
Cycles found -> canonical key -> compare with the bank -> new cycles rewound if within 8 of n/2 -> deals vs master.
Output modules/: LOG.txt, combo_cycles.tsv (front engine n key), new_cycles.tsv, new_deals.txt."""
import collections, subprocess, sys, os, time, gzip, glob, random
sys.path.insert(0, './code/linux/growth')
from fill_new import ps
from multiprocessing import Pool
S = os.path.dirname(os.path.abspath(__file__)) + '/'; O = S + 'modules/'
def log(*a):
    s = time.strftime('%H:%M:%S ') + ' '.join(map(str, a)); print(s, flush=True); open(O + 'LOG.txt', 'a').write(s + '\n')
cv = lambda s: (s.count('A'), s.count('K'), s.count('Q'), s.count('J'))
F = set(); E = collections.defaultdict(set); seen = set()
for l in open(O + 'split.tsv'):
    n, r, f, e = l.rstrip('\n').split('\t'); F.add(f); E[cv(e)].add(e); seen.add((f, e))
F = sorted(F)
def work(ix):
    fs = F[ix::16]; lines = []
    for f in fs:
        c = cv(f); need = (4 - c[0], 4 - c[1], 4 - c[2], 3 - c[3])
        for e in E.get(need, ()):
            n = len(f) + len(e) + 2
            if n <= 52 and n % 2 == 0 and (f, e) not in seen: lines.append(f + e)
    r = subprocess.run(['nice', '-n', '10', S + 'playlist'], input='\n'.join(lines) + '\n', capture_output=True, text=True)
    return len(lines), r.stdout.splitlines()
def key(st): return '/'.join(min(((a, b) if p == 0 else (b, a)) for a, b, p in st))
def canon(l):
    B, st = l.split('\t'); pos, p = st.split(); a, b = pos.split('/'); s = ps.loop_of((a, b, int(p)))
    return (len(B) + 2, key(s), B) if s else None
def deals(x):
    n, k = x; a, b = k.split('/'); st = ps.loop_of((a, b, 0)) or ps.loop_of((a, b, 1))
    gap = n // 2 - max(min(len(t[0]), len(t[1])) for t in st)
    if gap >= 9: return n, k, gap, []
    dl, c = ps.rewind(st, n // 2, 300); out = []
    for d in dl:
        D = d[:n // 2] + '/' + d[n // 2:]; q = D.split('/')
        if ps.loop_of((q[0], q[1], 0)): out.append(D)
    return n, k, gap, out
if __name__ == '__main__':
    t0 = time.time()
    # sanity: 10,000 seen pairs must all loop
    random.seed(1); smp = random.sample(sorted(seen), 10000)
    r = subprocess.run([S + 'playlist'], input='\n'.join(f + e for f, e in smp) + '\n', capture_output=True, text=True)
    log('sanity, seen pairs:', r.stderr.strip())
    games = 0; hits = []
    with Pool(8) as pool:
        for k, (g, out) in enumerate(pool.imap_unordered(work, range(16))):
            games += g; hits += out; log(f'part {k + 1}/16: games {games}, looping {len(hits)}')
        cyc = {}
        for x in pool.imap_unordered(canon, hits, chunksize=64):
            if x and (x[0], x[1]) not in cyc: cyc[(x[0], x[1])] = x[2]
    log(f'{games} unseen combinations played, {len(hits)} loop, {len(cyc)} distinct cycles; by size',
        dict(sorted(collections.Counter(n for n, k in cyc).items())))
    bank = set()
    for f in sorted(glob.glob('./results/cycle_bank/bank_*.txt.gz')):
        for l in gzip.open(f, 'rt'):
            w = l.split()
            if len(w) > 4 and w[1] == 'AAAAJJJJKKKKQQQQ': bank.add((int(w[2]), w[0]))
    new = sorted(x for x in cyc if x not in bank)
    with open(O + 'new_cycles.tsv', 'w') as f:
        for n, k in new: f.write(f'{n}\t{k}\t{cyc[(n, k)]}\n')
    log(f'NOT IN THE BANK: {len(new)} cycles; by size', dict(sorted(collections.Counter(n for n, k in new).items())))
    masters = {}; nd = []; gaps = collections.Counter(); rc = 0
    with Pool(8) as pool:
        for n, k, gap, dl in pool.imap_unordered(deals, new):
            gaps[min(gap, 9)] += 1; rc += bool(dl)
            if n not in masters:
                fn = f'./results/decks/c4_n{n}.txt.gz'
                masters[n] = {l.split()[3] for l in gzip.open(fn, 'rt') if l[0] != '#'} if os.path.exists(fn) else set()
            for d in dl:
                if d not in masters[n]: masters[n].add(d); nd.append(f'{n} {d} {k}')
    open(O + 'new_deals.txt', 'w').write(''.join(x + '\n' for x in nd))
    log(f'new cycles: gaps {dict(sorted(gaps.items()))}; reachable {rc}; NEW DEALS {len(nd)} by size',
        dict(sorted(collections.Counter(int(x.split()[0]) for x in nd).items())), f'; {(time.time() - t0) / 60:.1f} min')

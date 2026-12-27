"""Rewind the cycles of new_vs_bank.tsv (gap n/2 - M <= 8), replay deals, compare with the master lists.
Output newdeals/: LOG.txt, deals.txt (n deal cycle), reach.tsv (n key gap reachable)."""
import sys, os, gzip, collections, time, io, contextlib
sys.path.insert(0, './code/linux/growth')
with contextlib.redirect_stdout(io.StringIO()):
    from fill_new import ps
from multiprocessing import Pool
O = 'newdeals/'; os.makedirs(O, exist_ok=True)
def log(*a):
    s = time.strftime('%H:%M:%S ') + ' '.join(map(str, a)); print(s, flush=True); open(O + 'LOG.txt', 'a').write(s + '\n')
def deals(x):
    n, k = x; a, b = k.split('/'); st = ps.loop_of((a, b, 0)) or ps.loop_of((a, b, 1))
    gap = n // 2 - max(min(len(t[0]), len(t[1])) for t in st)
    if gap >= 9: return n, k, gap, [], True
    dl, comp = ps.rewind(st, n // 2, 300); out = []
    for d in dl:
        D = d[:n // 2] + '/' + d[n // 2:]; q = D.split('/')
        if ps.loop_of((q[0], q[1], 0)): out.append(D)
    return n, k, gap, out, comp
if __name__ == '__main__':
    X = [(int(a), b) for a, b in (l.rstrip('\n').split('\t') for l in open('new_vs_bank.tsv'))]
    log(f'{len(X)} new cycles'); t0 = time.time(); masters = {}; nd = []; gaps = collections.Counter(); rc = collections.Counter(); cut = 0
    fr = open(O + 'reach.tsv', 'w'); fd = open(O + 'deals.txt', 'w')
    with Pool(8) as pool:
        for i, (n, k, gap, dl, comp) in enumerate(pool.imap_unordered(deals, X)):
            gaps[min(gap, 9)] += 1; cut += not comp
            if dl: rc[n] += 1
            fr.write(f'{n}\t{k}\t{gap}\t{"yes" if dl else ("no" if gap < 9 and comp else "unknown")}\n')
            if n not in masters:
                fn = f'./results/decks/c4_n{n}.txt.gz'
                masters[n] = {l.split()[3] for l in gzip.open(fn, 'rt') if l[0] != '#'} if os.path.exists(fn) else set()
            for d in dl:
                if d not in masters[n]: masters[n].add(d); nd.append((n, d)); fd.write(f'{n} {d} {k}\n'); fd.flush()
            if (i + 1) % 500 == 0: log(f'{i + 1}/{len(X)}, reachable {sum(rc.values())}, new deals {len(nd)}, ETA {(time.time() - t0) / (i + 1) * (len(X) - i - 1) / 60:.1f} min')
    log(f'gaps {dict(sorted(gaps.items()))}; rewinds cut {cut}; reachable by size {dict(sorted(rc.items()))}; NEW DEALS {len(nd)} by size',
        dict(sorted(collections.Counter(n for n, d in nd).items())))

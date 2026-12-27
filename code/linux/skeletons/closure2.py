"""Free-court closure of the cycles found reachable by rewind_groups.py (except full pack 36), then complete rewinds
of every closure cycle not in the bank, deals compared with the repository lists and NEW_DEALS_task3.
Usage: closure2.py WORKERS [LIMIT]. Resumable by phase files. Output (cwd): sources.txt, new_cycles.txt, rewind_done.txt,
deals.txt (cycle deal tag), progress.log."""
import sys, os, glob, gzip, time, collections
import multiprocessing as mp
SC = '/tmp/bmn_scratch'
REPO = './'
sys.path.insert(0, f'{REPO}/code/gpu_bmn'); sys.path.insert(0, f'{SC}/perm'); sys.path.insert(0, f'{SC}/bank')
import process_skeleton as ps
from skel import decompose
from closure import placements, multinom
from rewind_groups import known_deals

CAP = 3_000_000
LOG = open('progress.log', 'a')


def log(s):
    LOG.write(f'{time.strftime("%H:%M:%S")} {s}\n'); LOG.flush()


def canon(st):
    k = min(((a, b) if p == 0 else (b, a)) for a, b, p in st)
    return k[0] + '/' + k[1]


def close_one(key):
    p, q = key.split('/')
    D = decompose({'P': p, 'Q': q, 'lead': 0})
    free, rank = D['free'], D['rank']
    if not free:
        return key, [], 0
    cnt = collections.Counter(rank[c] for c in free)
    if multinom(cnt) > CAP:
        return key, None, multinom(cnt)
    pl = placements(free, D['d'], collections.Counter(cnt))
    idx = {c: j for j, c in enumerate(free)}; tau = D['tau']; lay0 = D['seqs'][0]
    left = set(pl); out = []
    while left:
        f = left.pop(); g = f
        while True:
            g = tuple(g[idx[tau[c]]] for c in free)
            if g == f: break
            left.discard(g)
        fm = dict(zip(free, f))
        P = ''.join(fm.get(c, rank[c]) for c in lay0[0]); Q = ''.join(fm.get(c, rank[c]) for c in lay0[1])
        st = ps.loop_of((P, Q, lay0[2]) if lay0[2] == 0 else (Q, P, 0))
        if not st:
            return key, 'LEMMA_FAIL', 0
        out.append((canon(st), len(st)))
    return key, out, len(pl)


HALF = 0
def rew(item):
    key, n = item
    p, q = key.split('/')
    st = ps.loop_of((p, q, 0))
    dl, comp = ps.rewind(st, n // 2, 120)
    return key, comp, sorted(dl)


def main():
    workers = int(sys.argv[1]); limit = int(sys.argv[2]) if len(sys.argv) > 2 else None
    # sources: reachable cycles of rewind_groups.py, except full pack 36
    src = []
    for f in glob.glob(f'{SC}/bank/g_*/done.txt'):
        g = os.path.basename(os.path.dirname(f))[2:]
        pack, n = g.rsplit('_n', 1)
        if pack == 'AAAAJJJJKKKKQQQQ' and n == '36':
            continue
        for l in open(f):
            k, r, nd = l.split()
            if r == 'yes':
                src.append((k, pack, int(n)))
    if limit: src = src[:limit]
    groups = {(pk, n) for _, pk, n in src}
    log(f'sources {len(src)} in {len(groups)} pack/size groups')
    # canonical keys of all bank cycles of those groups
    bank = set()
    for f in sorted(glob.glob(f'{REPO}/results/cycle_bank/bank_0*.txt.gz')):
        for l in gzip.open(f, 'rt'):
            x = l.split()
            if len(x) == 5 and (x[1], int(x[2])) in groups:
                a, b = x[0].split('/'); st = ps.loop_of((a, b, 0))
                if st: bank.add(canon(st))
    log(f'bank cycles of these groups (canonical): {len(bank)}')
    # phase 1: closure
    gen = {}; packof = {}
    with mp.Pool(workers) as pool:
        for i, (key, out, npl) in enumerate(pool.imap_unordered(close_one, [k for k, _, _ in src], chunksize=4)):
            if out == 'LEMMA_FAIL':
                log(f'LEMMA FAILED for {key}'); continue
            if out is None:
                log(f'cap: {key} {npl} placements'); continue
            for c, T in out:
                gen[c] = T
    srcpack = {k: (pk, n) for k, pk, n in src}
    # pack of a generated cycle = pack of its cards
    new = [c for c in gen if c not in bank]
    log(f'closure: {len(gen)} distinct cycles, {len(gen) - len(new)} in the bank, {len(new)} NEW cycles')
    with open('new_cycles.txt', 'w') as fo:
        for c in new:
            fo.write(f'{c} {gen[c]}\n')
    # phase 2: rewinds of new cycles
    items = [(c, len(c) - 1) for c in new]
    known = {}; newdeals = set()
    for l in open(f'{REPO}/code/linux/bank_reach/NEW_DEALS_task3.txt'):
        if not l.startswith('#'): newdeals.add(l.split()[1].replace('/', ''))
    fd = open('deals.txt', 'w'); fr = open('rewind_done.txt', 'w')
    tag_count = collections.Counter(); reach = 0
    with mp.Pool(workers) as pool:
        for key, comp, dl in pool.imap_unordered(rew, items, chunksize=8):
            fr.write(f'{key} {"complete" if comp else "cut"} {len(dl)}\n')
            if dl:
                reach += 1
                pk = ''.join(sorted(c for c in key if c not in '-/')); n = len(key) - 1
                if (pk, n) not in known: known[(pk, n)] = known_deals(pk, n)
                kn, pats = known[(pk, n)]
                for d in dl:
                    h = ''.join('H' if c in 'QKA' else c for c in d)
                    tag = 'known' if d in kn else ('pattern' if h in pats else ('task3' if d in newdeals else 'NEW'))
                    tag_count[tag] += 1
                    fd.write(f'{key} {d[:n // 2]}/{d[n // 2:]} {tag}\n')
    fd.close(); fr.close()
    log(f'rewinds: {len(items)} new cycles, {reach} reachable, deals {dict(tag_count)}')
    log('all finished')


if __name__ == '__main__':
    main()

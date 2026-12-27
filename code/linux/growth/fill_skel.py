"""Skeleton filling (lemma L-C / L-E test). A free court of a cycle is one whose penalty is never completed (after at most
d blanks the opponent's court interrupts). Any rank with pen > d gives the same trick skeleton, so every valid filling
(free ranks permuted among the free slots, pack unchanged) should be a cycle. For every skeleton that contains a deal
(census, reach yes): enumerate all valid fillings, check each with loop_of, dedupe into cycles, compare with the bank and
the new files, rewind the new ones (L-E predicts: all are deals).
Usage: fill_skel.py WORKERS [--count] SIZE...   Output: sizes/new_N_fill.txt, sizes/FILL.txt, per size."""
import sys, collections, glob, time
from multiprocessing import Pool
SC = '/tmp/bmn_scratch'
sys.path.insert(0, SC); sys.path.insert(0, './code/gpu_bmn'); sys.path.insert(0, SC + '/perm')
from skel import decompose
import process_skeleton as ps
R = './'; G = R + 'code/linux/growth/'; P = 'AAAAJJJJKKKKQQQQ'
PEN = {'J': 1, 'Q': 2, 'K': 3, 'A': 4}
key = lambda st: min(((a, b) if p == 0 else (b, a)) for a, b, p in st)
def log(*a): print(time.strftime('%H:%M:%S'), *a, flush=True)

def template(k):
    """position string of the cycle with free slots, their d, and the free multiset"""
    p, q = k.split('/'); D = decompose({'P': p, 'Q': q, 'lead': 0}); rk = D['rank']
    a, b, l = D['seqs'][0]; lay = list(a) + list(b) if l == 0 else list(b) + list(a)
    L = len(a) if l == 0 else len(b)
    s = [rk[c] for c in lay]; slots = [i for i, c in enumerate(lay) if c in D['d']]
    return s, L, slots, [D['d'][lay[i]] for i in slots], collections.Counter(s[i] for i in slots)

def fillings(slots, d, cnt):
    out = []; cur = [None] * len(slots)
    def rec(i):
        if i == len(slots): out.append(tuple(cur)); return
        for r in 'JQKA':
            if cnt[r] and PEN[r] > d[i]:
                cnt[r] -= 1; cur[i] = r; rec(i + 1); cnt[r] += 1
    rec(0); return out

def job(arg):
    s, L, slots, f = arg; s = list(s)
    for i, r in zip(slots, f): s[i] = r
    a, b = ''.join(s[:L]), ''.join(s[L:]); st = ps.loop_of((a, b, 0))
    return (key(st), len(st)) if st and (a, b, 0) in st else None

def rw(k):
    n = len(k[0]) + len(k[1]); st = ps.loop_of((k[0], k[1], 0)); deals, complete = ps.rewind(st, n // 2, 300)
    return k, ('deal' if deals else ('no' if complete else 'open')), (sorted(deals)[0] if deals else '-')

def known_new(N):
    s = set(); fs = glob.glob(G + f'sizes/new_{N}*.txt') + ([G + 'new_36_round0.txt'] if N == 36 else []) + ([G + 'ALL_NEW_52.txt'] if N == 52 else [])
    for fn in fs:
        for l in open(fn):
            if not l.startswith('#'): s.add(tuple(l.split()[0].split('/')))
    return s

if __name__ == '__main__':
    W = int(sys.argv[1]); count = '--count' in sys.argv; sizes = [int(x) for x in sys.argv[2:] if x[0] != '-']
    with Pool(W) as pool:
        for N in sizes:
            groups = collections.defaultdict(list); reach = collections.defaultdict(collections.Counter)
            for l in open(SC + f'/census/call/{P}_n{N}.tsv'):
                x = l.rstrip('\n').split('\t'); groups[x[-1]].append(x[0]); reach[x[-1]][x[1]] += 1
            dsk = [sid for sid in groups if reach[sid]['yes']]
            tot = 0; tasks = []; per = {}
            for sid in dsk:
                s, L, slots, d, cnt = template(next(k for k in groups[sid]))
                F = fillings(slots, d, cnt); per[sid] = len(F); tot += len(F)
                if not count: tasks += [(tuple(s), L, tuple(slots), f) for f in F]
            log(f'{N} cards: {len(dsk)} deal skeletons, bank cycles in them {sum(len(groups[s]) for s in dsk)}, valid fillings {tot}, '
                f'largest {sorted(per.values())[-3:]}')
            if count: continue
            bank = {tuple(k.split('/')) for v in groups.values() for k in v}; new_old = known_new(N)
            cyc = {}; fail = 0
            for x in pool.imap_unordered(job, tasks, chunksize=64):
                if x is None: fail += 1
                else: cyc[x[0]] = x[1]
            inb = sum(1 for k in cyc if k in bank); inn = sum(1 for k in cyc if k not in bank and k in new_old)
            fresh = [k for k in cyc if k not in bank and k not in new_old]
            log(f'{N}: fillings {len(tasks)} -> not a cycle {fail}; distinct cycles {len(cyc)}: in bank {inb}, in new files {inn}, NEW {len(fresh)}; rewinding')
            res = {}; rc = collections.Counter()
            for k, rr, dd in pool.imap_unordered(rw, fresh, chunksize=4): res[k] = (cyc[k], rr, dd); rc[rr] += 1
            with open(G + f'sizes/new_{N}_fill.txt', 'w') as f:
                f.write('# key pack n tricks reach deal  (skeleton filling of deal skeletons; verified by loop_of; not in the bank nor earlier new files)\n')
                for k, (t, rr, dd) in sorted(res.items()): f.write(f'{k[0]}/{k[1]} {P} {N} {t} {rr} {dd}\n')
            line = (f'{N} cards: {len(dsk)} deal skeletons, valid fillings {len(tasks)}, not a cycle {fail}, distinct cycles {len(cyc)} '
                    f'(bank {inb}, earlier new {inn}, NEW {len(fresh)}), NEW reach {dict(rc)}')
            log(line)
            with open(G + 'sizes/FILL.txt', 'a') as f: f.write(time.strftime('%Y-%m-%d %H:%M ') + line + '\n')

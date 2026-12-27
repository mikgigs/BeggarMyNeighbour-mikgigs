"""Fill out the skeletons of all new cycles found by the growth work (any pack, any size). Per (pack, size, skeleton):
every valid filling of the free courts (pen > d, free multiset kept) is a cycle (filling lemma); new ones (not in the
bank, not in any input file) are kept. Reach is a skeleton property in all data so far: for skeletons that contain a
deal every new filling is rewound (verified deals); for the others a sample of 3 is rewound (label 'no*' = predicted).
Skeletons with more than CAP fillings are skipped (logged). Output sizes/skelfill/.
Usage: fill_new.py WORKERS FILE...   (lines 'key pack n ... [reach]'; reach yes/deal = deal skeleton)"""
import sys, collections, glob, time, gzip, os, random
from multiprocessing import Pool
SC = '/tmp/bmn_scratch'
sys.path.insert(0, SC); sys.path.insert(0, './code/gpu_bmn'); sys.path.insert(0, SC + '/perm')
from skel import decompose
import process_skeleton as ps
R = './'; G = R + 'code/linux/growth/'; O = os.environ.get('FILL_OUT', G + 'sizes/skelfill/')
PEN = {'J': 1, 'Q': 2, 'K': 3, 'A': 4}; CAP = 200000
key = lambda st: min(((a, b) if p == 0 else (b, a)) for a, b, p in st)
def log(*a):
    s = time.strftime('%H:%M:%S ') + ' '.join(map(str, a)); print(s, flush=True)
    with open(O + 'LOG.txt', 'a') as f: f.write(time.strftime('%Y-%m-%d ') + s + '\n')
def skel_of(k):
    p, q = k.split('/')
    try: D = decompose({'P': p, 'Q': q, 'lead': 0})
    except Exception: return k, None
    fs = set(D['free']); rk = D['rank']; traj = []
    for t in range(D['ps']):
        a, b, l = D['seqs'][t]
        A = ''.join('*' if x in fs else rk[x] for x in a); B = ''.join('*' if x in fs else rk[x] for x in b)
        traj.append(A + '/' + B if l == 0 else B + '/' + A)
    return k, min(traj)
def tasks_of(k):
    p, q = k.split('/'); D = decompose({'P': p, 'Q': q, 'lead': 0}); rk = D['rank']
    a, b, l = D['seqs'][0]; lay = list(a) + list(b) if l == 0 else list(b) + list(a); L = len(a) if l == 0 else len(b)
    s = [rk[c] for c in lay]; slots = [i for i, c in enumerate(lay) if c in D['d']]; d = [D['d'][lay[i]] for i in slots]
    cnt = collections.Counter(s[i] for i in slots); out = []; cur = [None] * len(slots)
    def rec(i):
        if len(out) > CAP: return
        if i == len(slots):
            t = s[:]
            for j, r in zip(slots, cur): t[j] = r
            out.append(''.join(t[:L]) + '/' + ''.join(t[L:])); return
        for r in 'JQKA':
            if cnt[r] and PEN[r] > d[i]: cnt[r] -= 1; cur[i] = r; rec(i + 1); cnt[r] += 1
    rec(0); return out
def kv(pos):
    a, b = pos.split('/'); st = ps.loop_of((a, b, 0))
    return (key(st), len(st)) if st and (a, b, 0) in st else None
def rw(k):
    n = len(k[0]) + len(k[1])
    if n % 2: return k, 'odd', '-'
    st = ps.loop_of((k[0], k[1], 0)); deals, complete = ps.rewind(st, n // 2, 120)
    return k, ('deal' if deals else ('no' if complete else 'open')), (sorted(deals)[0] if deals else '-')

if __name__ == '__main__':
    os.makedirs(O, exist_ok=True)
    W = int(sys.argv[1]); cyc = {}            # key -> (pack, n, reach)
    for fn in sys.argv[2:]:
        for l in open(fn):
            x = l.split()
            if l.startswith('#') or len(x) < 3 or '/' not in x[0]: continue
            r = x[4] if len(x) > 4 else '?'
            cyc[x[0]] = (x[1], int(x[2]), 'deal' if r in ('deal', 'yes') else r)
    combos = {(p, n) for p, n, _ in cyc.values()}
    known = {tuple(k.split('/')) for k in cyc}
    for f in sorted(glob.glob(R + 'results/cycle_bank/bank_0*.txt.gz')):
        for l in gzip.open(f, 'rt'):
            x = l.split()
            if len(x) >= 3 and x[2].isdigit() and (x[1], int(x[2])) in combos: known.add(tuple(x[0].split('/')))
    log(f'{len(cyc)} input cycles in {len(combos)} (pack, size) groups; known keys {len(known)}')
    with Pool(W) as pool:
        groups = collections.defaultdict(list)
        for k, s in pool.imap_unordered(skel_of, list(cyc), chunksize=16):
            if s: groups[(cyc[k][0], cyc[k][1], s)].append(k)
        census = set()
        for f in glob.glob(SC + '/census/call/skel_*.tsv'):
            pk, n = os.path.basename(f)[5:-4].rsplit('_n', 1)
            for l in open(f): census.add((pk, int(n), l.rstrip('\n').split('\t')[-1]))
        todo = [g for g in groups if g not in census]
        log(f'{len(groups)} skeletons among the input cycles, {len(todo)} not in the bank census -> filling them')
        summary = collections.Counter(); per = collections.defaultdict(dict)
        for g in sorted(todo, key=lambda g: (g[1], g[0])):
            pk, n, s = g; reps = groups[g]
            F = tasks_of(reps[0])
            if len(F) > CAP: log(f'skip {pk} {n}: more than {CAP} fillings'); summary['skipped'] += 1; continue
            new = {}
            for x in pool.imap_unordered(kv, F, chunksize=64):
                if x and x[0] not in known and x[0] not in new: new[x[0]] = x[1]
            for k in new: known.add(k)
            lab = collections.Counter(cyc[k][2] for k in reps).most_common(1)[0][0]
            todo_rw = list(new) if lab == 'deal' else random.Random(1).sample(list(new), min(3, len(new)))
            got = {k: (r, d) for k, r, d in pool.imap_unordered(rw, todo_rw, chunksize=2)}
            for k, t in new.items():
                r, d = got.get(k, (lab + '*', '-'))
                per[(pk, n)][k] = (t, r, d); summary[r] += 1
            if new: log(f'{pk} {n}: skeleton with {len(reps)} input cycles ({lab}): fillings {len(F)}, NEW cycles {len(new)}, '
                        f'rewound {dict(collections.Counter(got[k][0] for k in got))}')
        for (pk, n), d in per.items():
            with open(O + f'fill_{pk}_{n}.txt', 'w') as f:
                f.write('# key pack n tricks reach deal  (filling of a new skeleton; reach with * = predicted from the skeleton)\n')
                for k, (t, r, dl) in sorted(d.items()): f.write(f'{k[0]}/{k[1]} {pk} {n} {t} {r} {dl}\n')
    line = f'fill_new: {len(todo)} new skeletons filled; new cycles by reach {dict(summary)}'
    log(line)

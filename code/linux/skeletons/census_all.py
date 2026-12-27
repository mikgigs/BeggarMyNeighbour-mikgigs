"""Skeleton census of every (pack, even size) that has both reachable and unreachable bank cycles.
Reach labels: bank export, updated by the complete rewinds (rb_done.txt) and rewind_groups.py (g_*/done.txt). Parallel, resumable per group.
Usage: census_all.py WORKERS [--list]   Output: call/<pack>_n<n>.tsv (key reach ps free dmax closest sid), call/skel_<pack>_n<n>.tsv,
call/summary.txt (one line per finished group), call/progress.log
"""
import sys, os, gzip, glob, time, hashlib, collections
import multiprocessing as mp
sys.path.insert(0, '/tmp/bmn_scratch/perm')
from skel import decompose

REPO = './'
SC = '/tmp/bmn_scratch'


def labels():
    lab = {}
    for f in sorted(glob.glob(f'{REPO}/results/cycle_bank/bank_0*.txt.gz')):
        for l in gzip.open(f, 'rt'):
            x = l.split()
            if len(x) == 5 and int(x[2]) % 2 == 0 and int(x[2]) <= 52:
                lab[x[0]] = [x[1], int(x[2]), x[4]]
    for l in open(f'{SC}/bank/rb_done.txt'):
        k, st, nd = l.split()
        if k in lab:
            lab[k][2] = 'yes' if int(nd) else ('no' if st == 'complete' else 'cut')
    for f in glob.glob(f'{SC}/bank/g_*/done.txt'):
        for l in open(f):
            k, r, nd = l.split()
            if k in lab:
                lab[k][2] = r
    return lab


def work(key):
    p, q = key.split('/')
    D = decompose({'P': p, 'Q': q, 'lead': 0})
    fs = set(D['free']); rk = D['rank']
    traj = []
    for t in range(D['ps']):
        a, b, l = D['seqs'][t]
        A = ''.join('*' if x in fs else rk[x] for x in a); B = ''.join('*' if x in fs else rk[x] for x in b)
        traj.append(A + '/' + B if l == 0 else B + '/' + A)
    closest = max(min(len(a), len(b)) for a, b, _ in D['seqs'])
    sk = min(traj)
    free = ''.join(sorted(rk[x] for x in D['free'])) or '-'
    dmax = max(D['d'].values()) if D['d'] else 0
    return key, D['ps'], free, dmax, closest, hashlib.sha1(sk.encode()).hexdigest()[:12], sk


def main():
    workers = int(sys.argv[1])
    lab = labels()
    groups = collections.defaultdict(list)
    for k, (pack, n, r) in lab.items():
        groups[(pack, n)].append((k, r))
    todo = []
    for g, v in groups.items():
        rs = collections.Counter(r for _, r in v)
        if rs['yes'] and rs['no']:
            todo.append((len(v), g, dict(rs)))
    todo.sort()                                   # small groups first: results arrive early
    if '--list' in sys.argv:
        for n, g, rs in todo:
            print(n, g, rs)
        print('groups', len(todo), 'cycles', sum(n for n, _, _ in todo)); return
    os.makedirs('call', exist_ok=True)
    log = open('call/progress.log', 'a'); summ = open('call/summary.txt', 'a')
    log.write(f'{time.ctime()}: {len(todo)} groups, {sum(n for n, _, _ in todo)} cycles\n'); log.flush()
    for n, (pack, size), rs in todo:
        out = f'call/{pack}_n{size}.tsv'
        if os.path.exists(out + '.FINISHED'):
            continue
        done = {}
        if os.path.exists(out):
            for l in open(out):
                x = l.rstrip('\n').split('\t'); done[x[0]] = x
        v = [k for k, r in groups[(pack, size)] if k not in done]
        reach = dict(groups[(pack, size)])
        fo = open(out, 'a'); fsk = open(f'call/skel_{pack}_n{size}.tsv', 'a')
        seen = set()
        t0 = time.time()
        with mp.Pool(workers) as pool:
            for i, (key, ps_, free, dmax, closest, sid, sk) in enumerate(pool.imap_unordered(work, v, chunksize=16)):
                row = [key, reach[key], str(ps_), free, str(dmax), str(closest), sid]
                fo.write('\t'.join(row) + '\n'); done[key] = row
                if sid not in seen:
                    seen.add(sid); fsk.write(f'{sid}\t{sk}\n')
                if (i + 1) % 20000 == 0:
                    fo.flush(); fsk.flush()
                    log.write(f'{time.strftime("%H:%M:%S")}   {pack} n={size}: {i + 1}/{len(v)} {time.time() - t0:.0f}s\n'); log.flush()
        fo.close(); fsk.close()
        # summary: skeletons, mixed, rule test (closest >= n/2-8 and dmax <= 1)
        by = collections.defaultdict(list)
        for x in done.values():
            by[x[6]].append(x)
        mixed = sum(1 for s, xs in by.items() if len({x[1] for x in xs if x[1] in ('yes', 'no')}) > 1)
        tab = collections.Counter()
        for s, xs in by.items():
            r = 'yes' if any(x[1] == 'yes' for x in xs) else 'no'
            rule = max(int(x[5]) for x in xs) >= size // 2 - 8 and int(xs[0][4]) <= 1
            tab[(rule, r)] += 1
        line = (f'{pack} n={size}: cycles {len(done)} {rs}, skeletons {len(by)}, MIXED {mixed}, '
                f'rule&reach {tab[(True, "yes")]}, rule&unreach {tab[(True, "no")]}, norule&reach {tab[(False, "yes")]}, norule&unreach {tab[(False, "no")]}')
        summ.write(line + '\n'); summ.flush()
        open(out + '.FINISHED', 'w').write(time.ctime())
        log.write(f'{time.strftime("%H:%M:%S")} FINISHED {line}\n'); log.flush()
    log.write('all finished\n')


if __name__ == '__main__':
    main()

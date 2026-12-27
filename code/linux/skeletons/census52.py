"""Skeleton census of the 52-card full-pack bank cycles.
Per cycle: skeleton (free courts as '*', canonical = smallest position of the skeleton trajectory, leader's hand first),
skeleton period, free courts, max blanks paid to a free court, closest hand, tricks, reach (bank label, updated by
the complete-rewind results if present). Parallel, resumable. Usage: census52.py WORKERS [LIMIT]
Output: census_done.tsv (key reach T ps free dmax closest skel_id), skeletons.tsv (skel_id skeleton), census.log
"""
import sys, os, gzip, glob, time, hashlib
import multiprocessing as mp
sys.path.insert(0, '/tmp/bmn_scratch/perm')
from skel import decompose

REPO = './'
TASK1 = '/tmp/bmn_scratch/bank/rb_done.txt'


def work(item):
    key, reach = item
    p, q = key.split('/')
    D = decompose({'P': p, 'Q': q, 'lead': 0})
    fs = set(D['free']); rk = D['rank']
    traj = []
    closest = 0
    for t in range(D['ps']):
        a, b, l = D['seqs'][t]
        A = ''.join('*' if x in fs else rk[x] for x in a)
        B = ''.join('*' if x in fs else rk[x] for x in b)
        traj.append(A + '/' + B if l == 0 else B + '/' + A)
    for a, b, l in D['seqs']:
        closest = max(closest, min(len(a), len(b)))
    sk = min(traj)
    sid = hashlib.sha1(sk.encode()).hexdigest()[:12]
    free = ''.join(sorted(rk[x] for x in D['free'])) or '-'
    dmax = max(D['d'].values()) if D['d'] else 0
    return key, reach, D['kT'] // max(1, D['kT'] // max(1, len(D['seqs']))), D['ps'], free, dmax, closest, sid, sk


def main():
    workers = int(sys.argv[1]); limit = int(sys.argv[2]) if len(sys.argv) > 2 else None
    upd = {}
    if os.path.exists(TASK1):
        for l in open(TASK1):
            k, st, nd = l.split()
            upd[k] = 'yes' if int(nd) else ('no' if st == 'complete' else 'cut')
    items = []
    for f in sorted(glob.glob(f'{REPO}/results/cycle_bank/bank_0*.txt.gz')):
        for l in gzip.open(f, 'rt'):
            x = l.split()
            if len(x) == 5 and x[1] == 'AAAAJJJJKKKKQQQQ' and x[2] == '52':
                items.append((x[0], upd.get(x[0], x[4])))
    if limit:
        items = items[:limit]
    done = set()
    if os.path.exists('census_done.tsv'):
        done = {l.split('\t')[0] for l in open('census_done.tsv')}
    seen_sk = set()
    if os.path.exists('skeletons.tsv'):
        seen_sk = {l.split('\t')[0] for l in open('skeletons.tsv')}
    todo = [it for it in items if it[0] not in done]
    fo, fs, log = open('census_done.tsv', 'a'), open('skeletons.tsv', 'a'), open('census.log', 'a')
    log.write(f'{time.ctime()}: {len(items)} cycles, {len(todo)} to do, {workers} workers\n'); log.flush()
    t0 = time.time(); k = 0
    with mp.Pool(workers) as pool:
        for key, reach, _, ps_, free, dmax, closest, sid, sk in pool.imap_unordered(work, todo, chunksize=16):
            k += 1
            fo.write(f'{key}\t{reach}\t{ps_}\t{free}\t{dmax}\t{closest}\t{sid}\n')
            if sid not in seen_sk:
                seen_sk.add(sid); fs.write(f'{sid}\t{sk}\n'); fs.flush()
            if k % 5000 == 0 or k == len(todo):
                fo.flush(); el = time.time() - t0
                log.write(f'{time.strftime("%H:%M:%S")} {k}/{len(todo)}, skeletons {len(seen_sk)}, {el:.0f}s, ETA {el / k * (len(todo) - k) / 60:.0f} min\n'); log.flush()
    log.write('finished\n')


if __name__ == '__main__':
    main()

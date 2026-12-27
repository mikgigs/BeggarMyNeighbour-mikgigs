"""Skeletons of the new cycles (growth work) vs the census skeletons of the bank, same definition as census_all.py:
free courts -> '*', canonical = smallest position of the skeleton trajectory. Per size: new cycles, distinct skeletons,
skeletons not in the bank census, split by reach. Usage: new_skel.py WORKERS SIZE... -> sizes/SKELETONS.txt (+ list)"""
import sys, glob, collections, hashlib
from multiprocessing import Pool
SC = '/tmp/bmn_scratch'
sys.path.insert(0, SC + '/perm')
from skel import decompose
R = './'; G = R + 'code/linux/growth/'; P = 'AAAAJJJJKKKKQQQQ'

def work(key):
    p, q = key.split('/')
    try: D = decompose({'P': p, 'Q': q, 'lead': 0})
    except Exception: return key, None
    fs = set(D['free']); rk = D['rank']; traj = []
    for t in range(D['ps']):
        a, b, l = D['seqs'][t]
        A = ''.join('*' if x in fs else rk[x] for x in a); B = ''.join('*' if x in fs else rk[x] for x in b)
        traj.append(A + '/' + B if l == 0 else B + '/' + A)
    return key, min(traj)

def files(N):
    f = glob.glob(G + f'sizes/new_{N}*.txt')
    if N == 36: f.append(G + 'new_36_round0.txt')
    if N == 52: f.append(G + 'ALL_NEW_52.txt')
    return f

if __name__ == '__main__':
    W = int(sys.argv[1]); out = open(G + 'sizes/SKELETONS.txt', 'a'); lst = open(G + 'sizes/new_skeletons.txt', 'a')
    for N in map(int, sys.argv[2:]):
        known = {l.rstrip('\n').split('\t')[-1] for l in open(SC + f'/census/call/skel_{P}_n{N}.tsv')}
        reach = {}
        for fn in files(N):
            for l in open(fn):
                x = l.split()
                if not l.startswith('#') and len(x) > 4: reach[x[0]] = x[4]
        sk = {}
        with Pool(W) as pool:
            for k, s in pool.imap_unordered(work, list(reach), chunksize=8): sk[k] = s
        by = collections.defaultdict(collections.Counter)
        for k, s in sk.items():
            if s: by[s][reach[k]] += 1
        new = {s: c for s, c in by.items() if s not in known}
        line = (f'{N} cards: {len(reach)} new cycles ({dict(collections.Counter(reach.values()))}), {len(by)} distinct skeletons, '
                f'{len(by) - len(new)} already in the bank census ({len(known)}), {len(new)} NEW skeletons '
                f'(with a deal: {sum(1 for c in new.values() if c["deal"])}); failed {sum(1 for s in sk.values() if not s)}')
        print(line, flush=True); out.write(line + '\n'); out.flush()
        for s, c in sorted(new.items(), key=lambda t: -sum(t[1].values())):
            lst.write(f'{N}\t{s}\t{dict(c)}\n')
        lst.flush()

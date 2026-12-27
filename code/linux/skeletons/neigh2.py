"""Neighbourhood search, radius 2: two changes of the skeleton position (each as in neigh.py), every placement of the free courts.
Cycles not in the census and not met at radius 1 are rewound completely; results copied to code/linux/skeletons/.
Usage: neigh2.py WORKERS."""
import sys, time, collections, random
import multiprocessing as mp
sys.path.insert(0, '/tmp/bmn_scratch')
sys.path.insert(0, '/tmp/bmn_scratch/neigh')
import neigh
from neigh import mutations, work, canon, rew, ps, SC, REPO

LOG = open('neigh2.log', 'a')
def log(s):
    LOG.write(f'{time.strftime("%H:%M:%S")} {s}\n'); LOG.flush()


def work2(v1):
    found = {}
    for v2 in mutations(*v1):
        found.update(work(v2))
    return found


def main():
    workers = int(sys.argv[1])
    rows = [l.rstrip('\n').split('\t') for l in open(f'{SC}/census/census_done.tsv')]
    sk = dict(l.rstrip('\n').split('\t') for l in open(f'{SC}/census/skeletons.tsv'))
    by = collections.defaultdict(list)
    for r in rows: by[r[6]].append(r)
    level1 = set()
    for s, v in by.items():
        if v[0][1] == 'yes' or max(int(x[5]) for x in v) >= 18:
            A, B = sk[s].split('/'); level1 |= mutations(A, B)
    level1 = sorted(level1); random.Random(2).shuffle(level1)
    seen1 = {l.split()[0] for l in open('neigh_cycles.txt')}
    known52 = {l.strip().replace('/', '') for l in open(f'{REPO}/results/standard_pack/deals_52_all.txt') if '/' in l}
    log(f'radius 2 from {len(level1)} radius-1 variants')
    allc = {}; t0 = time.time()
    with mp.Pool(workers) as pool:
        for i, found in enumerate(pool.imap_unordered(work2, level1, chunksize=2)):
            allc.update(found)
            if (i + 1) % 500 == 0:
                el = time.time() - t0
                log(f'  {i + 1}/{len(level1)}, cycles {len(allc)}, new beyond radius 1 {sum(1 for c in allc if c not in seen1)}, {el:.0f}s, ETA {el / (i + 1) * (len(level1) - i - 1) / 60:.0f} min')
    newc = [c for c in allc if c not in seen1]
    with open('neigh2_cycles.txt', 'w') as f:
        for c in newc: f.write(f'{c} {allc[c]}\n')
    log(f'radius 2: {len(allc)} cycles, {len(newc)} not met at radius 1 (radius-1 set includes the census)')
    reach = 0; newdeals = 0; cut = 0
    with mp.Pool(workers) as pool, open('neigh2_rewind.txt', 'w') as fr, open('neigh2_deals.txt', 'w') as fd:
        for key, comp, dl in pool.imap_unordered(rew, newc, chunksize=4):
            cut += not comp
            fr.write(f'{key} {"complete" if comp else "cut"} {len(dl)}\n')
            if dl:
                reach += 1
                for d in dl:
                    tag = 'known' if d in known52 else 'NEW'
                    newdeals += tag == 'NEW'
                    fd.write(f'{key} {d[:26]}/{d[26:]} {tag}\n')
                fd.flush()
    log(f'rewinds: {len(newc)}, cut {cut}, reachable {reach}, NEW standard deals {newdeals}')
    import shutil, os
    files = []
    if newc:
        shutil.copy('neigh2_cycles.txt', f'{REPO}/code/linux/skeletons/neigh2_52_cycles.txt'); files.append('code/linux/skeletons/neigh2_52_cycles.txt')
    if newdeals:
        shutil.copy('neigh2_deals.txt', f'{REPO}/code/linux/skeletons/neigh2_52_DEALS.txt'); files.append('code/linux/skeletons/neigh2_52_DEALS.txt')
    shutil.copy('neigh2.py', f'{REPO}/code/linux/skeletons/neigh2.py'); files.append('code/linux/skeletons/neigh2.py')
    log('all finished')


if __name__ == '__main__':
    main()

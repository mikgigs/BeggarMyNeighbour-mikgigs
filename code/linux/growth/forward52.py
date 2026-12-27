"""Forward reproduction of the 52-card deals of paper 1: skeletons -> all fillings (filling theorem) -> distinct cycles
-> complete backward play -> equal deals. Skeletons are taken from sizes/pattern/deals52_patterns.txt (one cycle per
skeleton as template). Compares with results/standard_pack/deals_52_all.txt.
Usage: forward52.py WORKERS"""
import sys, collections
from multiprocessing import Pool
sys.path.insert(0, './code/linux/growth')
from fill_new import tasks_of, kv, ps
R = './'
def rw(k):
    st = ps.loop_of((k[0], k[1], 0)); deals, complete = ps.rewind(st, 26, 600)
    return k, sorted(deals), complete
if __name__ == '__main__':
    W = int(sys.argv[1]); rep = {}; pat = {}
    for l in open(R + 'code/linux/growth/sizes/pattern/deals52_patterns.txt'):
        d, k, t, s, p = l.split(); rep.setdefault(s, k); pat[s] = p
    print(len(rep), 'skeletons from', len(set(pat.values())), 'patterns', flush=True)
    cyc = {}; per = collections.Counter()
    with Pool(W) as pool:
        for s, k in rep.items():
            F = tasks_of(k)
            got = {x[0] for x in pool.imap_unordered(kv, F, chunksize=32) if x}
            for c in got: cyc[c] = s
            per[pat[s]] += len(got)
        print(f'fillings -> {len(cyc)} distinct cycles', flush=True)
        deals = set(); incomplete = 0; nodeal = 0
        for k, ds, comp in pool.imap_unordered(rw, list(cyc), chunksize=1):
            deals.update(ds); incomplete += not comp; nodeal += not ds
    paper = {l.split()[0] for l in open(R + 'results/standard_pack/deals_52_all.txt') if l.strip() and not l.startswith('#')}
    deals = {d[:26] + "/" + d[26:] for d in deals}   # rewind writes the 52 cards without the split
    print(f'backward play: {len(deals)} equal deals; cycles without a deal {nodeal}; incomplete rewinds {incomplete}')
    print(f'paper 1 list: {len(paper)}; in both {len(deals & paper)}; only forward {len(deals - paper)}; only paper {len(paper - deals)}')
    print('cycles per pattern:', dict(per))

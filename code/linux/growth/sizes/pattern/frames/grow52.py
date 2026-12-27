"""52 from 50/48 seeds: bigger hand at the J- state, k = 2 or 4 blanks inserted into the front (the leading run or one
front gap, before each of the first 3 courts), last T = 12/16/18 cards reshuffled. Cycles vs the 52 bank; new ones rewound."""
import sys; sys.argv = ['x', '52', 'yes', '32', '1', '1']
exec(open('tailgen.py').read().split("if __name__")[0])
from multiprocessing import Pool
def seeds_at(n):
    out = []
    for f in sorted(glob.glob('./results/cycle_bank/bank_*.txt.gz')):
        for l in gzip.open(f, 'rt'):
            w = l.split()
            if len(w) > 4 and w[1] == 'AAAAJJJJKKKKQQQQ' and w[2] == str(n) and w[4] == 'yes': out.append(w[0])
    return out
def run(job):
    B, T, sd = job
    r = subprocess.run(['nice', '-n', '10', S + 'seedcyc', '52', '300000', str(sd), B[:-T]], capture_output=True, text=True); out = set()
    for l in r.stdout.split('\n'):
        if l:
            pos, p = l.split(); a, b = pos.split('/'); st = ps.loop_of((a, b, int(p)))
            if st: out.add(key(st))
    return out
if __name__ == '__main__':
    master = {l.split()[3] for l in gzip.open('./results/decks/c4_n52.txt.gz', 'rt') if l[0] != '#'}
    t0 = time.time()
    with Pool(8) as pool:
        grown = set()
        for n0, k in ((50, 2), (48, 4)):
            sd = sorted({b for kk, b in pool.imap_unordered(seed_of, seeds_at(n0), chunksize=32) if b})
            for B in sd:
                cpos = [i for i, c in enumerate(B) if c != '-'][:3]
                for at in [0] + cpos: grown.add(B[:at] + '-' * k + B[at:])
        jobs = [(B, T, i) for i, B in enumerate(sorted(grown)) for T in (12, 16, 18)]
        log(f'52 from 50/48 seeds: {len(grown)} grown bigger hands, {len(jobs)} jobs of 300k states')
        found = set(); done = 0
        for out in pool.imap_unordered(run, jobs):
            found |= out; done += 1
            if done % 300 == 0 or done == len(jobs):
                log(f'{done}/{len(jobs)} jobs; cycles found {len(found)}, not in bank {len(found - bank)}; ETA {(time.time()-t0)/done*(len(jobs)-done)/60:.1f} min')
        new = sorted(found - bank); open(O + 'grow52_new_cycles.txt', 'w').write('\n'.join(new) + '\n')
        gaps = collections.Counter(); nd = set(); rc = 0
        for k, gap, dl in pool.imap_unordered(deals, new):
            gaps[min(gap, 9)] += 1; rc += bool(dl); nd |= {d for d in dl if d not in master}
        open(O + 'grow52_new_deals.txt', 'w').write(''.join(f'52 {d}\n' for d in sorted(nd)))
        log(f'new cycles {len(new)}, gaps {dict(sorted(gaps.items()))}, reachable {rc}, NEW DEALS {len(nd)}')

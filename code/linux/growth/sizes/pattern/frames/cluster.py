import sys; sys.argv = ['x', '52', 'yes', '32', '1', '1']
exec(open('tailgen.py').read().split("if __name__")[0])
from multiprocessing import Pool
T = 18; GAMES = '10000000'
def run(job):
    F, sd = job
    r = subprocess.run(['nice', '-n', '10', S + 'seedcyc', '52', GAMES, str(sd), F], capture_output=True, text=True)
    out = set()
    for l in r.stdout.split('\n'):
        if l:
            pos, p = l.split(); a, b = pos.split('/'); st = ps.loop_of((a, b, int(p)))
            if st: out.add(key(st))
    return F, out
with Pool(8) as pool:
    sd = sorted({b for k, b in pool.imap_unordered(seed_of, seeds_c, chunksize=32) if b})
fr = collections.Counter(B[:-T] for B in sd)
print(len(sd), 'seeds,', len(fr), 'distinct fronts (bigger hand minus last 18):')
for f, c in fr.most_common(8): print(f'  {c:3d}  {f}')
tops = [f for f, c in fr.most_common(8)]
jobs = [(f, i) for i in range(2) for f in tops]
t0 = time.time(); found = collections.defaultdict(set)
with Pool(8) as pool:
    for F, out in pool.imap_unordered(run, jobs):
        found[F] |= out; print(f'{time.time() - t0:5.0f}s front {F}: cycles {len(found[F])}, new {len(found[F] - bank)}', flush=True)
allc = set().union(*found.values()); new = allc - bank
open('cluster_new.txt', 'w').write('\n'.join(sorted(new)) + '\n')
print('TOTAL cycles', len(allc), 'not in bank', len(new))

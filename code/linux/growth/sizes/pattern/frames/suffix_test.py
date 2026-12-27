import sys; sys.argv = ['x', '52', 'yes', '38', '300000', '1']
exec(open('tailgen.py').read().split("if __name__")[0])
import random
from multiprocessing import Pool
def run(job):
    B, T, sd = job
    r = subprocess.run(['nice', '-n', '10', S + 'seedcyc2', '52', '2000000', str(sd), 'x', B[-T:]], capture_output=True, text=True)
    out = set()
    for l in r.stdout.split('\n'):
        if l:
            pos, p = l.split(); a, b = pos.split('/'); st = ps.loop_of((a, b, int(p)))
            if st: out.add(key(st))
    return T, out
with Pool(8) as pool:
    sd = sorted({b for k, b in pool.imap_unordered(seed_of, seeds_c, chunksize=32) if b})
    random.seed(4); sd = random.sample(sd, 40)
    res = collections.defaultdict(set)
    for T, out in pool.imap_unordered(run, [(B, T, i) for i, B in enumerate(sd) for T in (14, 18, 22, 26)]): res[T] |= out
for T in sorted(res): print(f'suffix kept {T}: cycles {len(res[T])}, not in bank {len(res[T] - bank)}')
new = set().union(*res.values()) - bank
open('suffix_new.txt', 'w').write('\n'.join(sorted(new)) + '\n'); print('total new', len(new))

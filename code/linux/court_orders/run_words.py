"""Run a long search one winner word at a time. Finished words are skipped, so it can be stopped and started again.
usage: python run_words.py PROGRAM p Bmin Bmax OUTDIR [mirror]      threads: OMP_NUM_THREADS
One file per word: OUTDIR/wNNN.txt; finished = it has a TOTAL line. Prints progress and the time left."""
import os, sys, subprocess, time
prog, p, lo, hi, out = sys.argv[1:6]; mir = 'mirror' in sys.argv[6:]; os.makedirs(out, exist_ok=True); P = int(p)
def words():
    N, seen = 1 << P, set(); L = 2 * P if mir else P; F = (1 << L) - 1
    for w in range(1, N - 1) if not mir else range(1, N, 2):
        rows = [(w << P) | (N - 1 - w)] if mir else [w, N - 1 - w]
        seen.add(min(((v << i) | (v >> (L - i))) & F for v in rows for i in range(L)))
    return len(seen)
n = words(); f = lambda k: os.path.join(out, 'w%03d.txt' % k)
done = lambda k: os.path.exists(f(k)) and 'TOTAL' in open(f(k)).read()
todo = [k for k in range(n) if not done(k)]; t0 = time.time(); print(n, 'words,', len(todo), 'to run', flush=True)
for i, k in enumerate(todo):
    env = dict(os.environ, PART='%d/100000' % k); env.pop('MIRROR', None)
    if mir: env['MIRROR'] = '1'
    r = subprocess.run([prog, p, lo, hi], env=env, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    if r.returncode or 'TOTAL' not in r.stdout: print('word', k, 'FAILED:', r.returncode, r.stderr[-300:], flush=True); continue
    open(f(k), 'w').write(r.stdout); e = time.time() - t0
    print('word %d done, %d of %d, %d cycles, %.0f s, about %.0f s left' % (k, n - len(todo) + i + 1, n, r.stdout.count('\nC ') + r.stdout.startswith('C '), e, e / (i + 1) * (len(todo) - i - 1)), flush=True)
bad = [k for k in range(n) if not done(k)]
cyc = sorted({l for k in range(n) if done(k) for l in open(f(k)) if l.startswith('C ')})
open(os.path.join(out, 'cycles.txt'), 'w').writelines(cyc); print('missing words:', bad or 'none', '| distinct cycles:', len(cyc))

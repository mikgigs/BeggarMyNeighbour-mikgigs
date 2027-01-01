"""Run a long search one winner word at a time. Finished words are skipped, so it can be stopped and started again.
usage: python run_words.py PROGRAM p Bmin Bmax OUTDIR [mirror] [first] [list]      threads: OMP_NUM_THREADS
One file per word: OUTDIR/wNNN.txt; finished = it has a TOTAL line.
first: the winner words most like those of the known cycles come first (6 runs of equal winners, then 7 or 8, none longer than 4), then all others. Only the order changes.
list: print the words in this order and stop. Prints progress and the time left."""
import os, sys, subprocess, time
prog, p, lo, hi, out = sys.argv[1:6]; mir = 'mirror' in sys.argv[6:]; first = 'first' in sys.argv[6:]; os.makedirs(out, exist_ok=True); P = int(p)
def words():
    N, seen = 1 << P, set(); L = 2 * P if mir else P; F = (1 << L) - 1
    for w in range(1, N - 1) if not mir else range(1, N, 2):
        rows = [(w << P) | (N - 1 - w)] if mir else [w, N - 1 - w]
        seen.add(min(((v << i) | (v >> (L - i))) & F for v in rows for i in range(L)))
    return sorted(seen)
def tier(v):
    L = 2 * P if mir else P; b = format(v, '0%db' % L); k = next(i for i in range(L) if b[i] != b[i - 1]); b = b[k:] + b[:k]; r = [1]
    for x, y in zip(b, b[1:]):
        if x == y: r[-1] += 1
        else: r.append(1)
    n = len(r) // (2 if mir else 1); return 0 if n == 6 and max(r) <= 4 else 1 if n in (7, 8) and max(r) <= 4 else 2
W = words(); n = len(W); f = lambda k: os.path.join(out, 'w%03d.txt' % k)
done = lambda k: os.path.exists(f(k)) and 'TOTAL' in open(f(k)).read()
order = sorted(range(n), key=lambda k: (tier(W[k]) if first else 0, k)); T = [sum(tier(v) == t for v in W) for t in (0, 1, 2)]
if first: print('words with 6 runs: %d, 7 or 8 runs: %d, others: %d' % tuple(T))
if 'list' in sys.argv[6:]: print(*order); sys.exit()
todo = [k for k in order if not done(k)]; t0 = time.time(); print(n, 'words,', len(todo), 'to run', flush=True)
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

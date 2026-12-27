"""Cheap test of the swap-rule predictions: lazy search (blocks/lazy, exact, T3 stop) at the bottom of the parent's
window and +2; parents as positive controls. Hits -> cycle key -> pattern. Log blocks/predtest.log."""
import subprocess, os, sys, time, io, contextlib, collections
sys.path.insert(0, './code/linux/growth')
with contextlib.redirect_stdout(io.StringIO()):
    from fill_new import ps
from engmut_class import one, known
B = os.path.dirname(os.path.abspath(__file__)) + '/'
def log(s):
    s = time.strftime('%H:%M:%S ') + s; print(s, flush=True); open(B + 'predtest.log', 'a').write(s + '\n')
JOBS = [  # (kind, word, sizes)
    ('control', '**J******JKJQ/Q*J', [36]), ('pred', '**J******JKJA/A*J', [36, 38]),
    ('control', '**JKJ******JQ/Q*J', [36]), ('pred', '**JKJ******JA/A*J', [36, 38]),
    ('control', '**J******JQJQ/Q*J', [38]), ('pred', '**J******JAJA/A*J', [38, 40]),
    ('control', '**JQJ******JQ/Q*J', [38]), ('pred', '**JAJ******JA/A*J', [38, 40]),
    ('control', '**Q**JJJKQ/*K*Q*J', [34]), ('pred', '**K**JJJQK/*Q*K*J', [34, 36]),
]
env = dict(os.environ, OMP_NUM_THREADS='8')
for kind, w, sizes in JOBS:
    for n in sizes:
        t = time.time(); r = subprocess.run(['nice', '-n', '10', B + 'lazy', str(n), w], capture_output=True, text=True, env=env)
        keys = set()
        for l in r.stdout.splitlines():
            a, b = l.split()[2].split('/'); s = ps.loop_of((a, b, 0))
            if s: keys.add('/'.join(min(((x, y) if q == 0 else (y, x)) for x, y, q in s)))
        pats = collections.Counter()
        for k in keys:
            y = one(f'{n}\t{k}\tx\n'); p = y[2].replace('-', '') if y else '?'
            pats[p + (' (known)' if known(p) else ' (NEW)')] += 1
        log(f'{kind:7s} {w:22s} n={n}: {len(keys)} cycles; patterns {dict(pats)}; {time.time() - t:.0f} s')

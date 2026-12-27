"""Block census: for a frame head|_|_tail/second, every pair of slot blocks (each = courts from Q,K,A,* then one J) with
the right total length and at most 4 of each fixed rank, searched exactly at the given sizes with lazyr (lazy gaps,
free-court stop, rank-demand stop). Hits are classified to their canonical pattern: known or NEW.
Usage: census.py FRAME SIZES(comma) [WORKERS] [--estimate]
Resumable: census/<frame>/done.tsv (word size hits seconds); hits.txt; LOG.txt with progress and ETA."""
import sys, os, itertools, subprocess, time, collections
from concurrent.futures import ThreadPoolExecutor, as_completed
D = os.path.dirname(os.path.abspath(__file__)) + '/'  # needs ./lazyr2 and ./classify built here (gcc -O3 -fopenmp -o lazyr2 lazyr2.c; gcc -O3 -o classify classify.c)
FR, SIZES = sys.argv[1], [int(x) for x in sys.argv[2].split(',')]
W = int(sys.argv[3]) if len(sys.argv) > 3 and sys.argv[3].isdigit() else 24
EST = '--estimate' in sys.argv
head, rest = FR.split('|_|_'); tail, second = rest.split('/')
O = D + 'census/' + FR.replace('|_|_', '_S_').replace('/', '_').replace('*', 's') + '/'; os.makedirs(O, exist_ok=True)
KNOWN = {l.split('\t')[0] for l in open(D + '../../complete/patterns_all.tsv') if l[0] != '#'}
def log(*a):
    s = time.strftime('%m-%d %H:%M:%S ') + ' '.join(map(str, a)); print(s, flush=True); open(O + 'LOG.txt', 'a').write(s + '\n')
L = 16 - len(head) - len(tail) - len(second)
words = []
for l1 in range(1, L):
    l2 = L - l1
    for inner in itertools.product('QKA*', repeat=L - 2):
        s1 = ''.join(inner[:l1 - 1]) + 'J'; s2 = ''.join(inner[l1 - 1:]) + 'J'
        w = head + s1 + s2 + tail + '/' + second
        c = collections.Counter(w)
        if c['J'] != 4 or any(c[r] > 4 for r in 'QKA'): continue
        if w.split('/')[0][-1] == '*' or second[-1] == '*': continue
        words.append(w)
jobs = [(w, n) for n in SIZES for w in words]
done = set()
if os.path.exists(O + 'done.tsv'):
    for l in open(O + 'done.tsv'): x = l.split('\t'); done.add((x[0], int(x[1])))
todo = [j for j in jobs if j not in done]
if EST:   # time a spread sample of 3*W jobs per size
    todo = [j for n in SIZES for j in [x for x in todo if x[1] == n][::max(1, len(words) // (3 * W))][:3 * W]]
log(f'frame {FR}: {len(words)} words x sizes {SIZES} = {len(jobs)} jobs; done {len(done)}; to run now {len(todo)}' + (' (estimate sample)' if EST else ''))
def run(j):
    w, n = j; t = time.time()
    r = subprocess.run([D + 'lazyr2', str(n), w], capture_output=True, text=True, env=dict(os.environ, OMP_NUM_THREADS='1', GAPFREE='1'))
    return w, n, r.stdout, time.time() - t
t0 = time.time(); k = 0; secs = collections.defaultdict(list); newp = collections.Counter(); kn = collections.Counter()
with ThreadPoolExecutor(W) as ex:
    for f in as_completed([ex.submit(run, j) for j in todo]):
        w, n, out, dt = f.result(); k += 1; secs[n].append(dt)
        hits = [l for l in out.splitlines() if l.startswith('H ')]
        if hits:
            cl = subprocess.run([D + 'classify'], input='\n'.join(hits) + '\n', capture_output=True, text=True).stdout.splitlines()
            with open(O + 'hits.txt', 'a') as h:
                for c in cl:
                    p = c.split('\t')[0]; tag = 'known' if p in KNOWN else 'NEW'
                    (kn if tag == 'known' else newp)[p] += 1
                    h.write(f'{w}\t{n}\t{tag}\t{c}\n')
            if any(c.split('\t')[0] not in KNOWN for c in cl): log(f'NEW pattern from {w} at {n}: {sorted({c.split(chr(9))[0] for c in cl} - KNOWN)}')
        if not EST: open(O + 'done.tsv', 'a').write(f'{w}\t{n}\t{len(hits)}\t{dt:.1f}\n')
        if k % max(1, len(todo) // 50) == 0 or k == len(todo):
            el = time.time() - t0; log(f'{k}/{len(todo)} jobs, {el / 60:.1f} min, ETA {el / k * (len(todo) - k) / 60:.1f} min; patterns known {dict(kn)}; NEW {dict(newp)}')
for n in SIZES:
    if secs[n]:
        m = sum(secs[n]) / len(secs[n]); log(f'size {n}: mean {m:.2f} s/job (max {max(secs[n]):.1f}); full size {len(words)} jobs -> {m * len(words) / W / 3600:.2f} h on {W} workers')

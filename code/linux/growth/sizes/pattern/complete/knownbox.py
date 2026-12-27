"""Complete the gap box of every known full-pack pattern (values seen at any size, last gap of each hand = penalty),
all sizes <= 52, with patbox_r. New skeletons -> filled and rewound (closeness < 9) -> deals vs master."""
import glob, collections, math, sys, io, contextlib, subprocess, os, gzip, time
sys.path.insert(0, './code/linux/growth')
with contextlib.redirect_stdout(io.StringIO()):
    from pattern_gaps import gaps
from fill_new import skel_of, tasks_of, ps
from multiprocessing import Pool
S = os.path.dirname(os.path.abspath(__file__)) + '/'; O = S + 'knownbox/'; os.makedirs(O, exist_ok=True)
G = './code/linux/growth/sizes/pattern/'; P = {'J': 1, 'Q': 2, 'K': 3, 'A': 4}
def log(*a):
    s = time.strftime('%H:%M:%S ') + ' '.join(map(str, a)); print(s, flush=True); open(O + 'LOG.txt', 'a').write(s + '\n')
known = collections.defaultdict(set); skel = collections.defaultdict(set)
for f in glob.glob(S + 'cenwin/skel_n*.tsv'):
    n = int(f.rsplit('_n', 1)[1][:-4])
    for l in open(f): s = l.split('\t')[0]; known[n].add(s); skel[s.replace('-', '')].add(s)
for fn in glob.glob(G + '**/*skeletons*.txt', recursive=True):
    for l in open(fn):
        x = l.rstrip('\n').split('\t')
        if len(x) >= 3 and x[0] == 'AAAAJJJJKKKKQQQQ' and x[1].isdigit(): known[int(x[1])].add(x[2]); skel[x[2].replace('-', '')].add(x[2])
for l in open(S + 'modules/new_skeletons.tsv'):
    n, s, p = l.rstrip('\n').split('\t'); known[int(n)].add(s); skel[p].add(s)
lines = []
for p, ss in skel.items():
    box = None
    for s in ss:
        g = gaps(s)
        if box is None: box = [set() for _ in g]
        if len(g) == len(box):
            for i, v in enumerate(g): box[i].add(v)
    w = collections.Counter(c for c in p if c in P)
    it = iter([r for r in 'AKQJ' for _ in range(4 - w[r])]); fw = ''.join(next(it) if c == '*' else c for c in p)
    a, b = fw.split('/'); box[len(a)] = {P[a[-1]]}; box[-1] = {P[b[-1]]}
    lines.append(fw + ' ' + ' '.join(','.join(map(str, sorted(v))) for v in box))
log(f'{len(lines)} known patterns, box {sum(math.prod(len(g.split(",")) for g in l.split()[1:]) for l in lines):.3e}')
open(O + 'cand.txt', 'w').write('\n'.join(lines) + '\n')
os.chdir(S + 'full')
with open(O + 'patbox.log', 'w') as lg:
    subprocess.run(['nice', '-n', '10', './patbox_r', O + 'cand.txt', '28', O + 'hits.txt'], stdout=lg, env=dict(os.environ, OMP_NUM_THREADS='8', MAXN='52'))
new = {}; ncyc = 0
for l in open(O + 'hits.txt'):
    pos, n, lam, wi = l.split(); n = int(n); s = skel_of(pos)[1]; ncyc += 1
    if s and s not in known[n] and (n, s) not in new: new[(n, s)] = pos
log(f'{ncyc} cycles; {len(new)} NEW skeletons; by size {dict(sorted(collections.Counter(n for n, s in new).items()))}')
def lf(t): a, b, p = t; return (a, b) if p == 0 else (b, a)
def deals_of(pos):
    a, b = pos.split('/'); n = len(a) + len(b); out = []; keys = set()
    if n % 2: return n, pos, 'odd', []
    st0 = ps.loop_of((a, b, 0))
    if not st0: return n, pos, 'none', []
    if n // 2 - max(min(len(x[0]), len(x[1])) for x in st0) >= 9: return n, pos, 'far', []
    for f in tasks_of(pos):
        x, y = f.split('/'); st = ps.loop_of((x, y, 0))
        if not st or (x, y, 0) not in st: continue
        k = min('/'.join(lf(t)) for t in st)
        if k in keys: continue
        keys.add(k); dl, c = ps.rewind(st, n // 2, 300)
        for d in dl:
            D = d[:n // 2] + '/' + d[n // 2:]; q = D.split('/')
            if ps.loop_of((q[0], q[1], 0)): out.append(D)
    return n, pos, ('deal' if out else 'no'), out
with open(O + 'new_skeletons.tsv', 'w') as f:
    for (n, s), pos in sorted(new.items()): f.write(f'{n}\t{s}\t{s.replace("-", "")}\t{pos}\n')
masters = {}; nd = []; lab = collections.Counter()
with Pool(8) as pool:
    for n, pos, r, dl in pool.imap_unordered(deals_of, list(new.values())):
        lab[r] += 1
        if n not in masters:
            fn = f'./results/decks/c4_n{n}.txt.gz'
            masters[n] = {l.split()[3] for l in gzip.open(fn, 'rt') if l[0] != '#'} if os.path.exists(fn) else set()
        for d in dl:
            if d not in masters[n]: masters[n].add(d); nd.append(f'{n} {d}')
open(O + 'new_deals.txt', 'w').write(''.join(x + '\n' for x in nd))
log(f'new skeletons: {dict(lab)}; NEW DEALS {len(nd)} by size {dict(sorted(collections.Counter(int(x.split()[0]) for x in nd).items()))}')

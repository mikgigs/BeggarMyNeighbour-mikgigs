"""Relabelled patterns in the box of their source: every Q/K/A relabelling of a known full-pack pattern that is not
known (sizes/pattern/relabel/candidates.txt) takes, court by court, the gap values of the source pattern's known
skeletons; the last gap of each hand is the penalty of its last court. patbox_r plays every vector, sizes <= 52.
New skeletons: predicted unreachable if the smaller hand never comes within 6 cards of n/2, else rewound completely.
Output sizes/pattern/relabel/box_*. Usage: relabel_box.py THREADS"""
import sys, os, glob, collections, subprocess, time, math
from multiprocessing import Pool
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fill_new import skel_of, SC
from pattern_gaps import gaps
import process_skeleton as ps
G = os.path.dirname(os.path.abspath(__file__)) + '/'; O = G + 'sizes/pattern/relabel/'; TH = sys.argv[1]; TAG = os.environ.get('TAG', '')
P = {'J': 1, 'Q': 2, 'K': 3, 'A': 4}
def log(*a):
    s = time.strftime('%H:%M:%S ') + ' '.join(map(str, a)); print(s, flush=True)
    open(O + 'LOG.txt', 'a').write(time.strftime('%Y-%m-%d ') + s + '\n')
known = collections.defaultdict(set); skels = collections.defaultdict(set)
for f in glob.glob(SC + '/census/call/skel_AAAAJJJJKKKKQQQQ_n*.tsv'):
    n = int(f.rsplit('_n', 1)[1][:-4])
    for l in open(f): s = l.rstrip('\n').split('\t')[1]; known[n].add(s); skels[s.replace('-', '')].add(s)
for fn in glob.glob(G + 'sizes/pattern/**/*skeletons*.txt', recursive=True) + [G + 'sizes/pattern/perm_new.txt']:
    for l in open(fn):
        x = l.rstrip('\n').split('\t')
        if len(x) >= 2 and x[0].isdigit(): known[int(x[0])].add(x[1]); skels[x[1].replace('-', '')].add(x[1])
        elif len(x) >= 3 and x[1].isdigit() and x[0] == 'AAAAJJJJKKKKQQQQ': known[int(x[1])].add(x[2]); skels[x[2].replace('-', '')].add(x[2])
lines = {}
for l in open(O + os.environ.get('CAND', 'candidates.txt')):
    if l[0] == '#': continue
    fw, q, p = l.split()[:3]
    if q in skels: continue
    box = None
    for s in skels[p]:
        g = gaps(s)
        if box is None: box = [set() for _ in g]
        if len(g) == len(box):
            for i, v in enumerate(g): box[i].add(v)
    a, b = fw.split('/'); box[len(a)] = {P[a[-1]]}; box[-1] = {P[b[-1]]}
    lines[fw + ' ' + ' '.join(','.join(map(str, sorted(v))) for v in box)] = q
L_ = list(lines); tot = sum(math.prod(len(g.split(',')) for g in l.split()[1:]) for l in L_)
log(f'{len(L_)} relabelled candidates, box {tot:.3e}')
open(O + f'box{TAG}_cand.txt', 'w').write('\n'.join(L_) + '\n')
os.chdir(SC + '/full'); hf = O + f'box{TAG}_hits.txt'
with open(O + f'box{TAG}_patbox.log', 'w') as lg:
    subprocess.run(['nice', '-n', '10', './patbox_r', O + f'box{TAG}_cand.txt', '28', hf], stdout=lg, env=dict(os.environ, OMP_NUM_THREADS=TH, MAXN='52'))
new = {}; ncyc = 0
for l in open(hf):
    pos, n, lam, wi = l.split(); n = int(n); s = skel_of(pos)[1]; ncyc += 1
    if s and s not in known[n] and (n, s) not in new: new[(n, s)] = pos
log(f'{ncyc} cycles; {len(new)} new skeletons; patterns: ' + str(collections.Counter(s.replace("-", "") for n, s in new)))
def rw(pos):
    a, b = pos.split('/'); n = len(a) + len(b)
    if n % 2: return pos, 'odd', '-'
    st = ps.loop_of((a, b, 0))
    if n // 2 - max(min(len(x[0]), len(x[1])) for x in st) >= 7: return pos, 'pred-no', '-'
    deals, complete = ps.rewind(st, n // 2, 120)
    return pos, ('deal' if deals else ('no' if complete else 'open')), (sorted(deals)[0] if deals else '-')
with Pool(int(TH)) as pool: res = {p: (r, d) for p, r, d in pool.imap_unordered(rw, list(new.values()))}
with open(O + f'box{TAG}_new_skeletons.txt', 'w') as f:
    for (n, s), pos in sorted(new.items()): f.write(f'AAAAJJJJKKKKQQQQ\t{n}\t{s}\t{s.replace("-", "")}\t{pos}\t{res[pos][0]}\t{res[pos][1]}\n')
log('reach: ' + str(collections.Counter(r for r, d in res.values())) + '; with deals: ' +
    str(sorted({(n, s.replace('-', '')) for (n, s), pos in new.items() if res[pos][0] == 'deal'})))

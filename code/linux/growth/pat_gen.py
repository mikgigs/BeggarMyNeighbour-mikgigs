"""Pattern generator in rounds (closure). Pool = full-pack patterns of the census plus every new pattern found, each
with its gap box (values seen per gap in its skeletons) and up to 3 filled words. Operators on (filled word, box):
  perm   permute the J-ended blocks of the leading hand (box values move with their courts)
  swap   exchange the ranks of two courts of different rank, at least one of them working (box unchanged)
  cross  replace one J-ended block of the leading hand by a J-ended block of another pattern (courts, ranks and box
         values), keeping four courts of each rank
Each round plays all candidate boxes with patbox (C, all even sizes <= 52), reduces hits to skeletons, and adds new
skeletons and patterns to the pool; the next round works only from patterns that are new or changed. Stops when a
round finds nothing new or after ROUNDS rounds. Output sizes/pattern/gen/: skeletons.txt (n skeleton pattern round op),
hits_rN.txt, LOG. Usage: pat_gen.py THREADS ROUNDS OPS(e.g. perm,swap,cross)"""
import sys, os, glob, collections, subprocess, itertools, time, json
sys.path.insert(0, './code/linux/growth')
from fill_new import skel_of, SC
from pattern_gaps import gaps
from pat_mutate import filled
G = './code/linux/growth/'; O = os.environ.get('GEN_OUT', G + 'sizes/pattern/gen/'); C = SC + '/census/call/'
PEN = {'J': 1, 'Q': 2, 'K': 3, 'A': 4}; P4 = 'AAAAJJJJKKKKQQQQ'
TH, ROUNDS, OPS = sys.argv[1], int(sys.argv[2]), sys.argv[3].split(',')
os.makedirs(O, exist_ok=True)
def log(*a):
    s = time.strftime('%H:%M:%S ') + ' '.join(map(str, a)); print(s, flush=True)
    with open(O + 'LOG.txt', 'a') as f: f.write(time.strftime('%Y-%m-%d ') + s + '\n')
box = {}; fw = collections.defaultdict(set); known_sk = collections.defaultdict(set)   # pattern -> box; words; n -> skeletons
def add_skeleton(n, s):
    p = s.replace('-', ''); g = gaps(s)
    if p not in box: box[p] = [set() for _ in g]
    if len(box[p]) != len(g): return
    for i, v in enumerate(g): box[p][i].add(v)
    known_sk[n].add(s)
for f in glob.glob(C + f'skel_{P4}_n*.tsv'):
    n = int(f.rsplit('_n', 1)[1][:-4])
    for l in open(f): add_skeleton(n, l.rstrip('\n').split('\t')[1])
for fn in ('words.txt', 'words_extra.txt'):
    for l in open(G + 'sizes/pattern/' + fn): x = l.split(); fw[x[1]].add(x[0])
for fn in ('perm_new.txt', 'box_new_skeletons.txt', 'gen/skeletons.txt', 'rule_new_skeletons.txt'):   # skeletons found earlier
    if os.path.exists(G + 'sizes/pattern/' + fn):
        for l in open(G + 'sizes/pattern/' + fn): x = l.rstrip('\n').split('\t'); add_skeleton(int(x[0]), x[1])
for fn in ('perm_hits.txt', 'box_hits.txt', 'rule_hits.txt') + tuple(glob.glob(G + 'sizes/pattern/gen/hits_r*.txt')):
    fn = fn if fn.startswith('/') else SC + '/full/' + fn
    if not os.path.exists(fn): continue
    for l in open(fn):
        r = filled(l.split()[0])
        if r and len(fw[r[0]]) < 3: fw[r[0]].add(r[1])
census_n = {n: set(v) for n, v in known_sk.items()}
def blocks_of(a):
    bl = []; cur = []
    for i, ch in enumerate(a):
        cur.append(i)
        if ch == 'J': bl.append(cur); cur = []
    return bl, cur
def line(w, cs): return w + ' ' + ' '.join(','.join(map(str, sorted(c))) for c in cs)
def candidates(active):
    out = {}
    pats = [p for p in box if fw[p] and '/' in p]
    for p in active:
        if not fw[p] or p not in box: continue
        a, b = p.split('/'); ca = len(a); cs = box[p]
        if len(cs) != len(p) + 1: continue
        bl, tail = blocks_of(a)
        for w in fw[p]:
            wa, wb = w.split('/')
            if 'perm' in OPS:
                for perm in set(itertools.permutations(range(len(bl)))):
                    order = [i for k in perm for i in bl[k]] + tail
                    nw = ''.join(wa[i] for i in order) + '/' + wb
                    gs = [cs[i] for i in order] + [{PEN[nw[len(order) - 1]]}] + cs[ca + 1:]
                    out[line(nw, gs)] = 'perm'
            if 'swap' in OPS:
                s = wa + wb; pp = a + b
                for i in range(len(s)):
                    for j in range(i + 1, len(s)):
                        if s[i] != s[j] and (pp[i] != '*' or pp[j] != '*'):
                            t = list(s); t[i], t[j] = t[j], t[i]; t = ''.join(t); nw = t[:ca] + '/' + t[ca:]
                            gs = [set(c) for c in cs]; gs[ca] = {PEN[nw[ca - 1]]}; gs[-1] = {PEN[nw[-1]]}
                            out[line(nw, gs)] = 'swap'
            if 'cross' in OPS:
                for q in pats:
                    if q == p: continue
                    qa, qb = q.split('/'); qcs = box[q]
                    if len(qcs) != len(q) + 1: continue
                    qbl, _ = blocks_of(qa)
                    for v in fw[q]:
                        va = v.split('/')[0]
                        for k, blk in enumerate(bl):
                            for qblk in qbl:
                                order_w = []; order_g = []
                                for kk, bb in enumerate(bl):
                                    if kk == k: order_w += [va[i] for i in qblk]; order_g += [qcs[i] for i in qblk]
                                    else: order_w += [wa[i] for i in bb]; order_g += [cs[i] for i in bb]
                                order_w += [wa[i] for i in tail]; order_g += [cs[i] for i in tail]
                                nw = ''.join(order_w) + '/' + wb
                                if sorted(nw.replace('/', '')) != sorted(P4): continue
                                gs = order_g + [{PEN[nw[len(order_w) - 1]]}] + cs[ca + 1:]
                                out[line(nw, gs)] = 'cross'
    return out
active = set(box)
for rnd in range(1, ROUNDS + 1):
    cand = candidates(active)
    wf = O + f'cand_r{rnd}.txt'; open(wf, 'w').write('\n'.join(cand) + '\n')
    tot = 1
    log(f'round {rnd}: {len(active)} active patterns -> {len(cand)} candidate words ({dict(collections.Counter(cand.values()))})')
    os.chdir(SC + '/full')
    with open(f'gen_r{rnd}.log', 'w') as lg:
        subprocess.run(['nice', '-n', '5', './patbox', wf, '28', O + f'hits_r{rnd}.txt'], stdout=lg, env=dict(os.environ, OMP_NUM_THREADS=TH))
    ops = list(cand.values()); newsk = collections.Counter(); newp = set(); changed = set(); bysize = collections.Counter()
    with open(O + 'skeletons.txt', 'a') as sf:
        for l in open(O + f'hits_r{rnd}.txt'):
            pos, n, lam, wi = l.split(); n = int(n); s = skel_of(pos)[1]
            if s is None or s in known_sk[n]: continue
            p = s.replace('-', ''); isnew = p not in box
            add_skeleton(n, s); changed.add(p); newsk[ops[int(wi)]] += 1; bysize[n] += 1
            if isnew: newp.add(p)
            r = filled(pos)
            if r and len(fw[r[0]]) < 3: fw[r[0]].add(r[1])
            sf.write(f'{n}\t{s}\t{p}\t{rnd}\t{ops[int(wi)]}\n')
    log(f'round {rnd}: new skeletons {sum(newsk.values())} by operator {dict(newsk)}, by size {dict(sorted(bysize.items()))}; '
        f'NEW patterns {len(newp)}; pool {len(box)} patterns')
    if not changed: log('closure reached'); break
    active = changed
log('done')

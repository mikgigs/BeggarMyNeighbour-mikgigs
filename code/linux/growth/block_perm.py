"""Pattern generator G2 (block permutation). Cut the leading hand of a pattern into blocks, each ending with a J
(the last block may end otherwise and stays last). Every distinct permutation of the J-ended blocks gives a candidate
pattern; the gap value sets move with their courts (box of box_run.py, mode 0), the trailing gap is the penalty of
the new last court. Candidates whose pattern is already known are skipped. Runs patbox and reports new skeletons and
new patterns. Usage: block_perm.py THREADS"""
import sys, os, glob, collections, subprocess, itertools, time
sys.path.insert(0, './code/linux/growth')
from fill_new import skel_of, SC
from pattern_gaps import gaps
G = './code/linux/growth/'; O = G + 'sizes/pattern/'; C = SC + '/census/call/'
PEN = {'J': 1, 'Q': 2, 'K': 3, 'A': 4}; P = 'AAAAJJJJKKKKQQQQ'
def log(*a):
    s = time.strftime('%H:%M:%S ') + ' '.join(map(str, a)); print(s, flush=True)
    with open(O + 'BOX_LOG.txt', 'a') as f: f.write(time.strftime('%Y-%m-%d ') + s + '\n')
cols = {}; cen = collections.defaultdict(set); known_p = set()
for f in glob.glob(C + f'skel_{P}_n*.tsv'):
    n = int(f.rsplit('_n', 1)[1][:-4])
    for l in open(f):
        s = l.rstrip('\n').split('\t')[1]; p = s.replace('-', ''); g = gaps(s); cen[n].add(s); known_p.add(p)
        cols.setdefault(p, [set() for _ in g])
        for i, v in enumerate(g): cols[p][i].add(v)
words = collections.defaultdict(list)
for fn in ('words.txt', 'words_extra.txt'):
    for l in open(O + fn): x = l.split(); words[x[1]].append(x[0]); known_p.add(x[1])
lines = []; cand = set()
for p, cs in cols.items():
    a, b = p.split('/'); ca = len(a)
    for w in words[p]:
        wa, wb = w.split('/')
        # blocks of the leading hand: indices of courts, cut after every J of the pattern
        blocks = []; cur = []
        for i, ch in enumerate(a):
            cur.append(i)
            if ch == 'J': blocks.append(cur); cur = []
        tail = cur
        for perm in set(itertools.permutations(range(len(blocks)))):
            order = [i for k in perm for i in blocks[k]] + tail
            np_ = ''.join(a[i] for i in order) + '/' + b
            if np_ in known_p: continue
            nw = ''.join(wa[i] for i in order) + '/' + wb
            gs = [cs[i] for i in order] + [{PEN[nw[len(order) - 1]]}] + cs[ca + 1:]
            cand.add(np_); lines.append(nw + ' ' + ' '.join(','.join(map(str, sorted(c))) for c in gs))
lines = sorted(set(lines))
open(O + 'perm_words.txt', 'w').write('\n'.join(lines) + '\n')
log(f'block permutation: {len(cand)} candidate patterns not known, {len(lines)} filled words with boxes')
os.chdir(SC + '/full')
with open('perm.log', 'w') as lg:
    subprocess.run(['nice', '-n', '5', './patbox', O + 'perm_words.txt', '27', 'perm_hits.txt'], stdout=lg, env=dict(os.environ, OMP_NUM_THREADS=sys.argv[1]))
res = collections.Counter(); newp = collections.defaultdict(set); news = set()
for l in open('perm_hits.txt'):
    pos, n, lam, wi = l.split(); s = skel_of(pos)[1]
    if s is None: continue
    n = int(n); pp = s.replace('-', '')
    if s in cen[n]: res['known skeleton'] += 1
    else:
        news.add((n, s)); res['new skeleton'] += 1
        if pp not in known_p: newp[pp].add(n)
with open(O + 'perm_new.txt', 'w') as f:
    for n, s in sorted(news): f.write(f'{n}\t{s}\t{s.replace("-", "")}\t{"NEWPATTERN" if s.replace("-", "") in newp else ""}\n')
log(f'block permutation: hits {dict(res)}; {len(news)} new skeletons; {len(newp)} NEW patterns: ' +
    ', '.join(f'{p} {sorted(v)}' for p, v in newp.items()))

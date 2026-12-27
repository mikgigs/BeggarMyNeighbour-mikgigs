"""Box closure of patterns. For every full-pack pattern, the box = product over gaps of the gap values seen in its known
skeletons (all sizes). patbox (C) plays every gap vector of the box with each filled word of the pattern, at every even
size up to 52 at once. Hits are reduced to skeletons and compared with the census: new skeletons are new mechanisms'
spacings that the bank never had. Usage: box_run.py THREADS MAXBOX [WIDEN]
WIDEN=1 adds max+1 to every gap set of size > 1; WIDEN=2 makes such sets the full interval min..max+1;
WIDEN=3 moves one fixed (single-valued) gap by 2, or one blank from one fixed gap to another."""
import sys, os, glob, collections, subprocess, time
sys.path.insert(0, './code/linux/growth')
from fill_new import skel_of, SC
from pattern_gaps import gaps
G = './code/linux/growth/'; O = G + 'sizes/pattern/'; C = SC + '/census/call/'
TH, MAXBOX = sys.argv[1], float(sys.argv[2]); WIDEN = int(sys.argv[3]) if len(sys.argv) > 3 else 0
tag = ['box', 'box_w', 'box_i', 'box_f'][WIDEN]
def log(*a):
    s = time.strftime('%H:%M:%S ') + ' '.join(map(str, a)); print(s, flush=True)
    with open(O + 'BOX_LOG.txt', 'a') as f: f.write(time.strftime('%Y-%m-%d ') + s + '\n')
P = 'AAAAJJJJKKKKQQQQ'
cols = collections.defaultdict(lambda: None); cen = collections.defaultdict(set)
for f in glob.glob(C + f'skel_{P}_n*.tsv'):
    n = int(f.rsplit('_n', 1)[1][:-4])
    for l in open(f):
        sid, s = l.rstrip('\n').split('\t'); p = s.replace('-', ''); g = gaps(s); cen[n].add(s)
        if cols[p] is None: cols[p] = [set() for _ in g]
        for i, v in enumerate(g): cols[p][i].add(v)
words = collections.defaultdict(list)
for fn in ('words.txt', 'words_extra.txt'):
    for l in open(O + fn): x = l.split(); words[x[1]].append(x[0])
lines = []; skipped = 0
for p, cs in cols.items():
    if WIDEN == 1: cs = [c | {max(c) + 1} if len(c) > 1 else c for c in cs]
    if WIDEN == 2: cs = [set(range(min(c), max(c) + 2)) if len(c) > 1 else c for c in cs]
    box = 1
    for c in cs: box *= len(c)
    if box > MAXBOX: skipped += 1; continue
    variants = [cs]
    if WIDEN == 3:   # each fixed gap moved by -1 or +1, one at a time, the other gaps as in the box
        fx = [i for i, c in enumerate(cs) if len(c) == 1]; variants = []
        for i in fx:      # one fixed gap moved by 2 (size stays even)
            variants.append(cs[:i] + [{v for v in (min(cs[i]) - 2, min(cs[i]) + 2) if v >= 0}] + cs[i + 1:])
        for i in fx:      # one blank moved from fixed gap i to fixed gap j
            for j in fx:
                if i != j and min(cs[i]) > 0:
                    v = [set(c) for c in cs]; v[i] = {min(cs[i]) - 1}; v[j] = {min(cs[j]) + 1}; variants.append(v)
    for v in variants:
        for w in words[p]: lines.append(w + ' ' + ' '.join(','.join(map(str, sorted(c))) for c in v))
open(O + f'{tag}_words.txt', 'w').write('\n'.join(lines) + '\n')
log(f'{tag}: {len(lines)} filled words from {len(cols) - skipped} patterns ({skipped} patterns with box > {MAXBOX:g} skipped)')
os.chdir(SC + '/full')
with open(f'{tag}.log', 'w') as lg:
    subprocess.run(['nice', '-n', '5', './patbox', O + f'{tag}_words.txt', '27', f'{tag}_hits.txt'], stdout=lg, env=dict(os.environ, OMP_NUM_THREADS=TH))
hits = [l.split() for l in open(f'{tag}_hits.txt')]
res = collections.defaultdict(collections.Counter); new = collections.defaultdict(set)
for pos, n, lam, wi in hits:
    s = skel_of(pos)[1]; n = int(n)
    if s is None: res[n]['undecomposable'] += 1; continue
    if s in cen[n]: res[n]['known'] += 1
    else: res[n]['NEW'] += 1; new[n].add(s)
with open(O + f'{tag}_new_skeletons.txt', 'w') as f:
    for n in sorted(new):
        for s in sorted(new[n]): f.write(f'{n}\t{s}\t{s.replace("-", "")}\n')
for n in sorted(res): log(f'{tag} {n} cards: hit cycles {dict(res[n])}, new skeletons {len(new[n])}')
log(f'{tag}: {len(hits)} hit cycles, {sum(len(v) for v in new.values())} NEW skeletons -> {tag}_new_skeletons.txt')

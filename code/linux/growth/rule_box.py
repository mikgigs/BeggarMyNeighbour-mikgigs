"""Rule box: crunch every pattern at every deck size up to 52 using the gap rules instead of only the observed values.
Per gap of a pattern (values seen over all its known skeletons):
  fixed  (one value, pattern with >= 2 skeletons)        -> that value            [rigidity]
  short  (varies, max <= 4)                               -> 0 .. max(3, max)
  long   (some value >= 5, even if seen only once)        -> every v = min mod 3, v <= 52   [quantised long gaps]
  patterns with a single skeleton: gaps before a free court '*' -> 0..3, others fixed
  trailing gap of each hand -> penalty of the last court [pile-tail lemma]
patbox_r (C, pruned at 52 cards) plays every vector with each filled word. Hits -> skeletons -> compared with the
census and with all skeletons found today. Usage: rule_box.py THREADS MAXBOX"""
import sys, os, glob, collections, subprocess, time, math
sys.path.insert(0, './code/linux/growth')
from fill_new import skel_of, SC
from pattern_gaps import gaps
from pat_mutate import filled
G = './code/linux/growth/'; O = G + 'sizes/pattern/'; C = SC + '/census/call/'
PEN = {'J': 1, 'Q': 2, 'K': 3, 'A': 4}; P4 = 'AAAAJJJJKKKKQQQQ'
TH, MAXBOX = sys.argv[1], float(sys.argv[2])
def log(*a):
    s = time.strftime('%H:%M:%S ') + ' '.join(map(str, a)); print(s, flush=True)
    with open(O + 'BOX_LOG.txt', 'a') as f: f.write(time.strftime('%Y-%m-%d ') + s + '\n')
sk = collections.defaultdict(set); census = collections.defaultdict(set); known = collections.defaultdict(set)
for f in glob.glob(C + f'skel_{P4}_n*.tsv'):
    n = int(f.rsplit('_n', 1)[1][:-4])
    for l in open(f): s = l.rstrip('\n').split('\t')[1]; sk[s.replace('-', '')].add(s); census[n].add(s); known[n].add(s)
for fn in ('perm_new.txt', 'box_new_skeletons.txt', 'gen/skeletons.txt'):
    if os.path.exists(O + fn):
        for l in open(O + fn): x = l.rstrip('\n').split('\t'); sk[x[1].replace('-', '')].add(x[1]); known[int(x[0])].add(x[1])
fw = collections.defaultdict(set)
for fn in ('words.txt', 'words_extra.txt'):
    for l in open(O + fn): x = l.split(); fw[x[1]].add(x[0])
for fn in ('perm_hits.txt', 'box_hits.txt'):
    for l in open(SC + '/full/' + fn):
        r = filled(l.split()[0])
        if r and len(fw[r[0]]) < 3: fw[r[0]].add(r[1])
for fn in glob.glob(O + 'gen/hits_r*.txt'):
    for l in open(fn):
        r = filled(l.split()[0])
        if r and len(fw[r[0]]) < 3: fw[r[0]].add(r[1])
lines = []; sizes = {}; skipped = []
for p, S in sk.items():
    if not fw[p]: continue
    V = [gaps(s) for s in S]; m = len(V[0])
    if any(len(v) != m for v in V): continue
    a, b = p.split('/'); ca = len(a); syms = list(a) + [None] + list(b) + [None]   # symbol after each gap
    cs = []
    for i in range(m):
        vals = {v[i] for v in V}
        if i == ca or i == m - 1: cs.append(vals)                      # trailing gaps (pile tail)
        elif max(vals) >= 5: r = min(vals) % 3; cs.append(set(range(r, 53, 3)))   # long gap, even if seen once
        elif len(vals) == 1 and len(S) >= 2: cs.append(vals)
        elif len(vals) == 1: cs.append(set(range(4)) if syms[i] == '*' else vals)
        elif max(vals) <= 4: cs.append(set(range(max(3, max(vals)) + 1)))
        else: cs.append(vals)
    bx = math.prod(len(c) for c in cs)
    if bx > MAXBOX: skipped.append((p, bx)); continue
    sizes[p] = bx
    for w in fw[p]: lines.append(w + ' ' + ' '.join(','.join(map(str, sorted(c))) for c in cs))
open(O + 'rule_words.txt', 'w').write('\n'.join(lines) + '\n')
log(f'rule box: {len(sizes)} patterns, {len(lines)} filled words, boxes before pruning {sum(sizes.values()):.3g}; '
    f'skipped {len(skipped)} with box > {MAXBOX:g}: {skipped[:5]}')
os.chdir(SC + '/full')
with open('rule.log', 'w') as lg:
    subprocess.run(['nice', '-n', '5', './patbox_r', O + 'rule_words.txt', '28', 'rule_hits.txt'], stdout=lg, env=dict(os.environ, OMP_NUM_THREADS=TH))
res = collections.defaultdict(collections.Counter); new = collections.defaultdict(set)
for l in open('rule_hits.txt'):
    pos, n, lam, wi = l.split(); n = int(n); s = skel_of(pos)[1]
    if s is None: continue
    if s in known[n]: res[n]['known'] += 1
    else: res[n]['NEW'] += 1; new[n].add(s)
with open(O + 'rule_new_skeletons.txt', 'w') as f:
    for n in sorted(new):
        for s in sorted(new[n]): f.write(f'{n}\t{s}\t{s.replace("-", "")}\n')
for n in sorted(res): log(f'rule box {n} cards: hit cycles {dict(res[n])}, new skeletons {len(new[n])}')
log(f'rule box: {sum(len(v) for v in new.values())} NEW skeletons -> rule_new_skeletons.txt')

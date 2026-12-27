"""Grammar generator for full-pack patterns. Every known pattern (with a filled word and its gap box) is cut into
  leading hand = first block + inner blocks (each ending with J) + tail (after the last J),  second hand.
Each piece keeps its courts, real ranks and per-court gap value sets. New candidates = first block x inner block x
inner block x tail x second hand (78 of 90 patterns have exactly three J-ended blocks in the leading hand), keeping
four courts of each rank (working ranks from the pieces, free courts refilled with the ranks left over, Aces first); the trailing gap of each hand is the penalty of its last court (pile-tail lemma). Known
patterns are skipped. patbox plays every box (all even sizes <= 52); hits -> skeletons -> new ones logged.
Output sizes/pattern/grammar/. Usage: pat_grammar.py THREADS MAXCAND   (env ALLV=1: every variant of each piece; new skeletons feed the next run)"""
import sys, os, glob, collections, subprocess, re, time, random
sys.path.insert(0, './code/linux/growth')
from fill_new import skel_of, SC
from pattern_gaps import gaps
from pat_mutate import filled
G = './code/linux/growth/'; O = G + 'sizes/pattern/grammar/'; C = SC + '/census/call/'
PEN = {'J': 1, 'Q': 2, 'K': 3, 'A': 4}; P4 = sorted('AAAAJJJJKKKKQQQQ')
TH, MAXC = sys.argv[1], int(sys.argv[2]); os.makedirs(O, exist_ok=True)
def log(*a):
    s = time.strftime('%H:%M:%S ') + ' '.join(map(str, a)); print(s, flush=True)
    with open(O + 'LOG.txt', 'a') as f: f.write(time.strftime('%Y-%m-%d ') + s + '\n')
# pool of skeletons (census + everything found today), boxes and filled words, as in pat_gen.py
box = {}; known = collections.defaultdict(set); fw = collections.defaultdict(set)
def add(n, s):
    p = s.replace('-', ''); g = gaps(s)
    if p not in box: box[p] = [set() for _ in g]
    if len(box[p]) == len(g):
        for i, v in enumerate(g): box[p][i].add(v)
    known[n].add(s)
for f in glob.glob(C + 'skel_AAAAJJJJKKKKQQQQ_n*.tsv'):
    n = int(f.rsplit('_n', 1)[1][:-4])
    for l in open(f): add(n, l.rstrip('\n').split('\t')[1])
for fn in ('perm_new.txt', 'box_new_skeletons.txt', 'gen/skeletons.txt', 'gen2/skeletons.txt', 'rule_new_skeletons.txt',
           'grammar/skeletons_all.txt'):
    if os.path.exists(G + 'sizes/pattern/' + fn):
        for l in open(G + 'sizes/pattern/' + fn): x = l.rstrip('\n').split('\t'); add(int(x[0]), x[1])
for fn in ('words.txt', 'words_extra.txt'):
    for l in open(G + 'sizes/pattern/' + fn): x = l.split(); fw[x[1]].add(x[0])
for fn in glob.glob(G + 'sizes/pattern/gen*/hits_r*.txt') + glob.glob(G + 'sizes/pattern/grammar/hits*.txt') + [SC + '/full/perm_hits.txt', SC + '/full/box_hits.txt']:
    if os.path.exists(fn):
        for l in open(fn):
            r = filled(l.split()[0])
            if r and len(fw[r[0]]) < 2: fw[r[0]].add(r[1])
# cut into pieces: a piece = tuple of (pattern symbol, rank, frozenset gaps)
first = collections.defaultdict(set); inner = collections.defaultdict(set); tails = collections.defaultdict(set); second = collections.defaultdict(set)
for p, cs in box.items():
    a, b = p.split('/'); ca = len(a)
    if len(cs) != len(p) + 1 or a.count('J') != 3: continue
    for w in fw[p]:
        wa, wb = w.split('/')
        items = [(a[i], wa[i], frozenset(cs[i])) for i in range(ca)]
        cut = [i + 1 for i, ch in enumerate(a) if ch == 'J']
        bl = [tuple(items[s:e]) for s, e in zip([0] + cut[:-1], cut)]
        first[''.join(x[0] for x in bl[0])].add(bl[0])
        for x in bl[1:]: inner[''.join(y[0] for y in x)].add(x)
        t = tuple(items[cut[-1]:]); tails[''.join(x[0] for x in t)].add(t)
        sh = tuple((b[i], wb[i], frozenset(cs[ca + 1 + i])) for i in range(len(b))); second[b].add(sh)
ALLV = os.environ.get('ALLV') == '1'
def pick(d):   # one representative piece per symbol string, or every variant with ALLV=1
    return [x for v in d.values() for x in (sorted(v, key=str) if ALLV else sorted(v, key=str)[:1])]
F, I, T, S = pick(first), pick(inner), pick(tails), pick(second)
log(f'pieces: {len(F)} first blocks, {len(I)} inner blocks, {len(T)} tails, {len(S)} second hands '
    f'-> at most {len(F) * len(I) ** 2 * len(T) * len(S):,} combinations')
known_p = set(box); lines = {}; tried = 0
rng = random.Random(1)
for f_ in F:
    for x in I:
        for y in I:
            for t in T:
                for s in S:
                    lead = f_ + x + y + t
                    allc = list(lead) + list(s)
                    work = collections.Counter(c[1] for c in allc if c[0] != '*')
                    if any(work[r] > 4 for r in 'JQKA') or len(allc) != 16: continue
                    # free courts take the ranks left over, highest penalty first (an Ace is admissible in any free slot)
                    left = [r for r in 'AKQJ' for _ in range(4 - work[r])]
                    if work['J'] != 4: continue                      # all four Jacks work in every known cycle
                    it = iter(left); rk = [c[1] if c[0] != '*' else next(it) for c in allc]
                    pat = ''.join(c[0] for c in lead) + '/' + ''.join(c[0] for c in s)
                    if pat in known_p: continue
                    w = ''.join(rk[:len(lead)]) + '/' + ''.join(rk[len(lead):])
                    gs = [sorted(c[2]) for c in lead] + [[PEN[rk[len(lead) - 1]]]] + [sorted(c[2]) for c in s] + [[PEN[rk[-1]]]]
                    lines[w + ' ' + ' '.join(','.join(map(str, g)) for g in gs)] = pat
log(f'{len(lines):,} new candidate patterns with four of each rank')
L = list(lines)
if len(L) > MAXC: L = rng.sample(L, MAXC); log(f'sampled {MAXC:,} of them')
open(O + 'cand.txt', 'w').write('\n'.join(L) + '\n')
os.chdir(SC + '/full')
with open('grammar.log', 'w') as lg:
    subprocess.run(['nice', '-n', '5', './patbox_r', O + 'cand.txt', '28', O + 'hits_' + time.strftime('%H%M%S') + '.txt'], stdout=lg, env=dict(os.environ, OMP_NUM_THREADS=TH))
res = collections.Counter(); newp = collections.defaultdict(set)
with open(O + 'skeletons.txt', 'w') as sf, open(O + 'skeletons_all.txt', 'a') as sa:
    for l in open(sorted(glob.glob(O + 'hits_*.txt'))[-1]):
        pos, n, lam, wi = l.split(); n = int(n); s = skel_of(pos)[1]
        if s is None or s in known[n]: res['known'] += 1; continue
        known[n].add(s); p = s.replace('-', ''); res['new skeleton'] += 1
        if p not in known_p: newp[p].add(n)
        sf.write(f'{n}\t{s}\t{p}\n'); sa.write(f'{n}\t{s}\t{p}\n')
log(f'grammar: hits {dict(res)}; NEW patterns {len(newp)}: ' + ', '.join(f'{p} {sorted(v)}' for p, v in list(newp.items())[:30]))

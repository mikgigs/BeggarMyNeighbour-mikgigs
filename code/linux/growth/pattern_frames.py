"""Frame-slot generator of full-pack patterns.
A 3-block pattern = head | slot1 | slot2 + tail / second hand, where head, slot1, slot2 end with J. The frame is
(head, tail, second hand); slots come from the alphabet of slot blocks seen in known patterns. Candidates = every frame x
ordered slot pair with four Jacks working and at most four of each other rank, not yet known. Free courts are filled
with the ranks left over, highest penalty first (as pat_grammar.py).
Output sizes/pattern/frames/: frames.txt (frame, realized slot pairs), candidates.txt (filled word, pattern, frame).
Usage: pattern_frames.py"""
import glob, collections, re, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fill_new import SC
G = os.path.dirname(os.path.abspath(__file__)) + '/'; O = G + 'sizes/pattern/frames/'; os.makedirs(O, exist_ok=True)
P = {'J': 1, 'Q': 2, 'K': 3, 'A': 4}
ps = collections.defaultdict(set)
for f in glob.glob(SC + '/census/call/skel_AAAAJJJJKKKKQQQQ_n*.tsv'):
    n = int(f.rsplit('_n', 1)[1][:-4])
    for l in open(f): ps[l.rstrip('\n').split('\t')[1].replace('-', '')].add(n)
for fn in glob.glob(G + 'sizes/pattern/**/*skeletons*.txt', recursive=True) + [G + 'sizes/pattern/perm_new.txt']:
    for l in open(fn):
        x = l.rstrip('\n').split('\t')
        if len(x) >= 2 and x[0].isdigit(): ps[x[1].replace('-', '')].add(int(x[0]))
def cut(p):
    a, b = p.split('/'); bl = re.findall(r'[^J]*J', a); return bl, a[len(''.join(bl)):], b
fr = collections.defaultdict(set); slots = set()
for p in ps:
    bl, t, b = cut(p)
    if len(bl) == 3: fr[(bl[0], t, b)].add((bl[1], bl[2])); slots |= {bl[1], bl[2]}
def fill(p):
    work = collections.Counter(c for c in p if c in P)
    if work['J'] != 4 or any(work[r] > 4 for r in 'QKA') or len(p) != 17: return None
    it = iter([r for r in 'AKQJ' for _ in range(4 - work[r])])
    return ''.join(next(it) if c == '*' else c for c in p)
with open(O + 'frames.txt', 'w') as f:
    for F in sorted(fr, key=lambda F: -len(fr[F])):
        f.write(f'{F[0]}|_|_{F[1]}/{F[2]}\t{len(fr[F])}\t' + ' '.join(f'{x}|{y}' for x, y in sorted(fr[F])) + '\n')
cand = []
for (h, t, b), real in fr.items():
    for x in sorted(slots):
        for y in sorted(slots):
            p = h + x + y + t + '/' + b
            if p in ps: continue
            w = fill(p)
            if w: cand.append((w, p, f'{h}|_|_{t}/{b}'))
open(O + 'candidates.txt', 'w').write(''.join(f'{w} {p} {F}\n' for w, p, F in cand))
print(f'{len(ps)} patterns, {sum(map(len, fr.values()))} with 3 blocks, {len(fr)} frames, {len(slots)} slot blocks; '
      f'{len(cand)} new candidates -> {O}candidates.txt')

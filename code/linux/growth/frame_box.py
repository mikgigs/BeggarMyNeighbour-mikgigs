"""Free-slot box search in the frames of one pack.
Frames (head|slot|slot tail/second, blocks ending with the cheapest court) are read from the known skeletons of the pack.
Slots: ANY two blocks ending with the cheapest court that fit the courts left by the frame (interiors over the other
ranks and '*'; every cheapest court working; at most the pack's count of each rank). Gaps: frame courts take the values
seen at their place in known skeletons of the frame (WIDE=1: short gaps 0..max(3, seen), long gaps the seen values and one
step of 3 either side); slot courts 0..3 plus the long values seen in slot places; the last gap of each
hand is the penalty of its last court (pile-tail lemma). patbox_r plays every vector, sizes <= 52.
New skeletons: if the cycle's smaller hand never comes within 6 cards of n/2 it is marked 'pred-no' (reachability law);
otherwise one cycle is rewound completely. Output sizes/pattern/framebox/<pack>_<set>_w<WIDE>/.
Usage: frame_box.py THREADS PACK all|reach WIDE"""
import sys, os, glob, re, collections, itertools, subprocess, time, math
from multiprocessing import Pool
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fill_new import skel_of, SC
from pattern_gaps import gaps
import process_skeleton as ps
G = os.path.dirname(os.path.abspath(__file__)) + '/'
P = {'J': 1, 'Q': 2, 'K': 3, 'A': 4}
TH, PACK, SET, WIDE = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4] == '1'
O = G + f'sizes/pattern/framebox/{PACK}_{SET}_w{int(WIDE)}' + os.environ.get('TAG', '') + '/'; os.makedirs(O, exist_ok=True)
CNT = collections.Counter(PACK); END = min(CNT, key='JQKA'.index); OTHER = [r for r in 'QKA' if r in CNT and r != END]
REACH = {'*AJ|_|_KKAK/K*J', '*QJ|_|_QKQK/K*J', '**J|_|_KQ*KQ/Q*J', '**J|_|_KQQ*KQ/Q*J'}
def log(*a):
    s = time.strftime('%H:%M:%S ') + ' '.join(map(str, a)); print(s, flush=True)
    open(O + 'LOG.txt', 'a').write(time.strftime('%Y-%m-%d ') + s + '\n')
known = collections.defaultdict(set); skels = collections.defaultdict(set)
for f in glob.glob(SC + f'/census/call/skel_{PACK}_n*.tsv'):
    n = int(f.rsplit('_n', 1)[1][:-4])
    for l in open(f): s = l.rstrip('\n').split('\t')[1]; known[n].add(s); skels[s.replace('-', '')].add(s)
if PACK == 'AAAAJJJJKKKKQQQQ':
    for fn in glob.glob(G + 'sizes/pattern/**/*skeletons*.txt', recursive=True) + [G + 'sizes/pattern/perm_new.txt']:
        for l in open(fn):
            x = l.rstrip('\n').split('\t')
            if len(x) >= 2 and x[0].isdigit(): known[int(x[0])].add(x[1]); skels[x[1].replace('-', '')].add(x[1])
            elif len(x) >= 3 and x[0] == PACK and x[1].isdigit(): known[int(x[1])].add(x[2]); skels[x[2].replace('-', '')].add(x[2])
def frame_of(p):
    a, b = p.split('/'); bl = re.findall(r'[^%s]*%s' % (END, END), a)
    return f'{bl[0]}|_|_{a[len("".join(bl)):]}/{b}' if len(bl) == 3 else None
frames = collections.defaultdict(list)
for p in skels:
    f = frame_of(p)
    if f: frames[f].append(p)
if SET == 'reach': frames = {f: v for f, v in frames.items() if f.replace('J', END) in REACH or f in REACH}
def widen(vals):
    vals = set(vals); out = set(range(0, max(3, max(v for v in vals if v < 5) if any(v < 5 for v in vals) else 3) + 1))
    for v in vals:
        if v >= 5: out |= {x for x in (v - 3, v, v + 3) if x >= 2}
    return sorted(out)
lines = {}; meta = {}
for F, pats in frames.items():
    head, rest = F.split('|_|_'); tail, sec = rest.split('/')
    hs, ts, ss = collections.defaultdict(set), collections.defaultdict(set), collections.defaultdict(set); slotv = set()
    for p in pats:
        a, b = p.split('/'); ca = len(a)
        for s in skels[p]:
            g = gaps(s)
            if len(g) != len(p) + 1: continue
            for i in range(len(head)): hs[i].add(g[i])
            for i in range(len(tail)): ts[i].add(g[ca - len(tail) + i])
            for i in range(len(b)): ss[i].add(g[ca + 1 + i])
            for i in range(len(head), ca - len(tail)): slotv.add(g[i])
    if not hs: continue
    fx = (lambda v: widen(v)) if WIDE else (lambda v: sorted(v))
    sv = sorted(set(range(4)) | {v for v in slotv if v >= 5})
    w0 = collections.Counter(c for c in head + tail + sec if c in P)
    L = len(PACK) - len(head + tail + sec) - 2
    if L < 0 or w0[END] + 2 != CNT[END]: continue
    for inner in itertools.product(OTHER + ['*'], repeat=L):
        w = w0 + collections.Counter(c for c in inner if c in P)
        if any(w[r] > CNT[r] for r in OTHER): continue
        for cut in range(L + 1):
            s1 = ''.join(inner[:cut]) + END; s2 = ''.join(inner[cut:]) + END
            pat = head + s1 + s2 + tail + '/' + sec
            if pat in skels: continue
            ww = collections.Counter(c for c in pat if c in P)
            it = iter([r for r in 'AKQJ' if r in CNT for _ in range(CNT[r] - ww[r])]); fw = ''.join(next(it) if c == '*' else c for c in pat)
            a, b = fw.split('/')
            gs = [fx(hs[i]) for i in range(len(head))] + [sv] * (len(s1) + len(s2)) + [fx(ts[i]) for i in range(len(tail))] \
                 + [[P[a[-1]]]] + [fx(ss[i]) for i in range(len(sec))] + [[P[b[-1]]]]
            lines[fw + ' ' + ' '.join(','.join(map(str, g)) for g in gs)] = pat; meta[pat] = F
PF=collections.defaultdict(float)
for l,p in lines.items(): PF[meta[p]]+=math.prod(len(g.split(',')) for g in l.split()[1:])
if os.environ.get('PERFRAME'):
    [print(f'{v:.2e}  {sum(1 for l,p in lines.items() if meta[p]==f)} words  {f}') for f,v in sorted(PF.items(),key=lambda t:t[1])]; sys.exit()
MF = float(os.environ.get('MAXFRAME', '1e30')); skipped = [f for f in PF if PF[f] > MF]
if skipped: log('frames left for the GPU (box too large here): ' + ', '.join(f'{f} {PF[f]:.1e}' for f in skipped))
lines = {l: p for l, p in lines.items() if PF[meta[p]] <= MF}; meta = {p: f for p, f in meta.items() if PF[f] <= MF}
L_ = list(lines); tot = sum(math.prod(len(g.split(',')) for g in l.split()[1:]) for l in L_)
log(f'{PACK} {SET} wide={WIDE}: {len(frames)} frames, {len(meta)} new patterns, {len(L_)} filled words, box {tot:.3e}')
if not L_ or tot > float(os.environ.get('MAXBOX', '3e10')): log('nothing to do or box too large'); sys.exit()
open(O + 'cand.txt', 'w').write('\n'.join(L_) + '\n')
os.chdir(SC + '/full'); hf = O + 'hits.txt'
with open(O + 'patbox.log', 'w') as lg:
    subprocess.run(['nice', '-n', '10', './patbox_r', O + 'cand.txt', '28', hf], stdout=lg, env=dict(os.environ, OMP_NUM_THREADS=TH, MAXN='52'))
new = {}; ncyc = 0
for l in open(hf):
    pos, n, lam, wi = l.split(); n = int(n); s = skel_of(pos)[1]; ncyc += 1
    if s and s not in known[n] and (n, s) not in new: new[(n, s)] = pos
log(f'{ncyc} cycles; {len(new)} new skeletons; new patterns: ' + str(collections.Counter(s.replace("-", "") for n, s in new if s.replace("-", "") not in skels)))
def rw(pos):
    a, b = pos.split('/'); n = len(a) + len(b)
    if n % 2: return pos, 'odd', '-'
    st = ps.loop_of((a, b, 0))
    if n // 2 - max(min(len(x[0]), len(x[1])) for x in st) >= 7: return pos, 'pred-no', '-'
    deals, complete = ps.rewind(st, n // 2, 120)
    return pos, ('deal' if deals else ('no' if complete else 'open')), (sorted(deals)[0] if deals else '-')
with Pool(int(TH)) as pool: res = {p: (r, d) for p, r, d in pool.imap_unordered(rw, list(new.values()))}
with open(O + 'new_skeletons.txt', 'w') as f:
    for (n, s), pos in sorted(new.items()): f.write(f'{PACK}\t{n}\t{s}\t{s.replace("-", "")}\t{pos}\t{res[pos][0]}\t{res[pos][1]}\n')
log('reach of new skeletons: ' + str(collections.Counter(r for r, d in res.values())) +
    '; with deals: ' + str(sorted({(n, s.replace('-', '')) for (n, s), pos in new.items() if res[pos][0] == 'deal'})))

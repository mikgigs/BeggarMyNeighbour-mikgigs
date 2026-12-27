"""Free slots in the frames that always reach (*AJ|_|_KKAK/K*J, *QJ|_|_QKQK/K*J, **J|_|_KQ*KQ/Q*J, **J|_|_KQQ*KQ/Q*J).
Slots are ANY two Jack-ended blocks that fit the courts left by the frame (interiors over Q, K, A and free '*', four
Jacks working, at most four of each rank). Gap box: the frame's own courts take the gap values seen at the same place in
known skeletons of the frame; slot courts take 0..3 plus the long values seen in slot places of the frame; the trailing
gap of each hand is the penalty of its last court (pile-tail lemma). patbox_r plays every vector (all even sizes <= 52).
New skeletons: one cycle each rewound completely. Output sizes/pattern/freeslot/. Usage: free_slot_box.py THREADS"""
import sys, os, glob, re, collections, itertools, subprocess, time
from multiprocessing import Pool
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fill_new import skel_of, SC
from pattern_gaps import gaps
import process_skeleton as ps
G = os.path.dirname(os.path.abspath(__file__)) + '/'; O = G + 'sizes/pattern/freeslot/'; os.makedirs(O, exist_ok=True)
P = {'J': 1, 'Q': 2, 'K': 3, 'A': 4}; TH = sys.argv[1]
FR = ['*AJ|_|_KKAK/K*J', '*QJ|_|_QKQK/K*J', '**J|_|_KQ*KQ/Q*J', '**J|_|_KQQ*KQ/Q*J']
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
def frame_of(p):
    a, b = p.split('/'); bl = re.findall(r'[^J]*J', a)
    return (f'{bl[0]}|_|_{a[len("".join(bl)):]}/{b}', bl) if len(bl) == 3 else (None, None)
lines = {}; meta = {}
for F in FR:
    head, rest = F.split('|_|_'); tail, sec = rest.split('/')
    hs, ts, ss = collections.defaultdict(set), collections.defaultdict(set), collections.defaultdict(set); slotv = set()
    for p, S in skels.items():
        f, bl = frame_of(p)
        if f != F: continue
        a, b = p.split('/'); ca = len(a)
        for s in S:
            g = gaps(s)
            for i in range(len(head)): hs[i].add(g[i])
            for i in range(len(tail)): ts[i].add(g[ca - len(tail) + i])
            for i in range(len(b)): ss[i].add(g[ca + 1 + i])
            for i in range(len(head), ca - len(tail)): slotv.add(g[i])
    if not hs: continue
    sv = sorted(set(range(4)) | {v for v in slotv if v >= 5})
    w0 = collections.Counter(c for c in head + tail + sec if c in P)
    L = 16 - sum(1 for c in head + tail + sec) - 2                     # slot interior courts
    for inner in itertools.product('QKA*', repeat=L):
        w = w0 + collections.Counter(c for c in inner if c in P)
        if w['J'] != 2 or any(w[r] > 4 for r in 'QKA'): continue       # 2 J in frame + 2 slot Jacks
        for cut in range(L + 1):
            s1 = ''.join(inner[:cut]) + 'J'; s2 = ''.join(inner[cut:]) + 'J'
            pat = head + s1 + s2 + tail + '/' + sec
            if pat in skels: continue
            ww = collections.Counter(c for c in pat if c in P)
            it = iter([r for r in 'AKQJ' for _ in range(4 - ww[r])]); fw = ''.join(next(it) if c == '*' else c for c in pat)
            a, b = fw.split('/')
            gs = [sorted(hs[i]) for i in range(len(head))] + [sv] * (len(s1) + len(s2)) + [sorted(ts[i]) for i in range(len(tail))] \
                 + [[P[a[-1]]]] + [sorted(ss[i]) for i in range(len(sec))] + [[P[b[-1]]]]
            lines[fw + ' ' + ' '.join(','.join(map(str, g)) for g in gs)] = pat; meta[pat] = F
log(f'{len(lines)} new free-slot patterns in {len(FR)} frames: ' + str(collections.Counter(meta.values())))
L_ = list(lines); open(O + 'cand.txt', 'w').write('\n'.join(L_) + '\n')
if os.environ.get('DRY'):
    import math; tot = sum(math.prod(len(g.split(',')) for g in l.split()[1:]) for l in L_); log(f'dry run: box {tot:.3e} vectors'); sys.exit()
os.chdir(SC + '/full'); hf = O + 'hits_' + time.strftime('%H%M%S') + '.txt'
with open('freeslot.log', 'w') as lg:
    subprocess.run(['nice', '-n', '10', './patbox_r', O + 'cand.txt', '28', hf], stdout=lg, env=dict(os.environ, OMP_NUM_THREADS=TH, MAXN='52'))
new = {}; cnt = collections.Counter()
for l in open(hf):
    pos, n, lam, wi = l.split(); n = int(n); s = skel_of(pos)[1]; cnt['cycles'] += 1
    if s and s not in known[n] and (n, s) not in new: new[(n, s)] = pos
log(f'{dict(cnt)} cycles; {len(new)} new skeletons: ' + str(collections.Counter(s.replace("-", "") for n, s in new)))
def rw(pos):
    a, b = pos.split('/'); n = len(a) + len(b)
    if n % 2: return pos, 'odd', '-'
    st = ps.loop_of((a, b, 0)); deals, complete = ps.rewind(st, n // 2, 120)
    return pos, ('deal' if deals else ('no' if complete else 'open')), (sorted(deals)[0] if deals else '-')
with Pool(int(TH)) as pool: res = {p: (r, d) for p, r, d in pool.imap_unordered(rw, list(new.values()))}
with open(O + 'new_skeletons.txt', 'w') as f:
    for (n, s), pos in sorted(new.items()): f.write(f'{n}\t{s}\t{s.replace("-", "")}\t{pos}\t{res[pos][0]}\t{res[pos][1]}\n')
log('reach of new skeletons: ' + str(collections.Counter(r for r, d in res.values())))

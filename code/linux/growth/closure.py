"""Closure of the rule-based generators on the full pack, round by round until a round finds no new skeleton:
 (a) relabel Q/K/A of every known pattern (including those found in earlier rounds) -> relabel_box.py
 (b) free slots in all frames with small boxes, gap boxes rebuilt from all known skeletons -> frame_box.py
 (c) ladder moves (two long gaps +-3, or one +-6) on every reachable skeleton found today or in this loop.
Every reachable new skeleton is filled (all admissible fillings), every cycle rewound completely, every equal deal
replayed and compared with the master list; new deals go to sizes/pattern/closure/new_deals_r<k>.txt.
Usage: closure.py THREADS MAXROUNDS"""
import sys, os, glob, collections, itertools, subprocess, time, gzip, re
from multiprocessing import Pool
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fill_new import skel_of, tasks_of, SC
import process_skeleton as ps
import rule_moves as rm
G = os.path.dirname(os.path.abspath(__file__)) + '/'; O = G + 'sizes/pattern/closure/'; os.makedirs(O, exist_ok=True)
TH, MAXR = sys.argv[1], int(sys.argv[2]); FULL = 'AAAAJJJJKKKKQQQQ'; P = {'J': 1, 'Q': 2, 'K': 3, 'A': 4}
def log(*a):
    s = time.strftime('%H:%M:%S ') + ' '.join(map(str, a)); print(s, flush=True)
    open(O + 'LOG.txt', 'a').write(time.strftime('%Y-%m-%d ') + s + '\n')
def known_skeletons():
    k = set(); reach_pos = []
    for f in glob.glob(SC + f'/census/call/skel_{FULL}_n*.tsv'):
        n = int(f.rsplit('_n', 1)[1][:-4])
        for l in open(f): k.add((n, l.rstrip('\n').split('\t')[1]))
    for fn in glob.glob(G + 'sizes/pattern/**/*skeletons*.txt', recursive=True) + [G + 'sizes/pattern/perm_new.txt']:
        for l in open(fn):
            x = l.rstrip('\n').split('\t')
            if len(x) >= 2 and x[0].isdigit(): k.add((int(x[0]), x[1])); r = x
            elif len(x) >= 3 and x[0] == FULL and x[1].isdigit(): k.add((int(x[1]), x[2])); r = x[1:]
            else: continue
            if 'deal' in x and any('/' in t and '*' not in t for t in x): reach_pos.append(next(t for t in x if '/' in t and '*' not in t and set(t) <= set('-JQKA/')))
    return k, reach_pos
def relabel_candidates(rnd):
    k, _ = known_skeletons(); pats = collections.defaultdict(set)
    for n, s in k: pats[s.replace('-', '')].add(n)
    out = {}
    for p in pats:
        for m in itertools.permutations('QKA'):
            mp = dict(zip('QKA', m)); q = ''.join(mp.get(c, c) for c in p)
            if q in pats or q in out: continue
            w = collections.Counter(c for c in q if c in P)
            if any(w[r] > 4 for r in 'QKA'): continue
            it = iter([r for r in 'AKQJ' for _ in range(4 - w[r])]); out[q] = (''.join(next(it) if c == '*' else c for c in q), p)
    fn = f'candidates_r{rnd}.txt'
    open(G + 'sizes/pattern/relabel/' + fn, 'w').write('# filled pattern source\n' + ''.join(f'{w} {q} {p}\n' for q, (w, p) in out.items()))
    return fn, len(out)
def lf(s): a, b, p = s; return (a, b) if p == 0 else (b, a)
def deals_of(pos):
    a, b = pos.split('/'); n = len(a) + len(b); out = []; keys = set()
    st0 = ps.loop_of((a, b, 0))
    if not st0 or n // 2 - max(min(len(x[0]), len(x[1])) for x in st0) >= 7: return n, [], 0
    d0, c0 = ps.rewind(st0, n // 2, 120)
    if not d0: return n, [], 0
    for f in tasks_of(pos):
        x, y = f.split('/'); st = ps.loop_of((x, y, 0))
        if not st or (x, y, 0) not in st: continue
        key = min('/'.join(lf(t)) for t in st)
        if key in keys: continue
        keys.add(key); dl, c = ps.rewind(st, n // 2, 300)
        for d in dl:
            D = d[:n // 2] + '/' + d[n // 2:]; q = D.split('/')
            if ps.loop_of((q[0], q[1], 0)): out.append(D)
    return n, out, len(keys)
masters = {}
def master(n):
    if n not in masters:
        f = f'./results/decks/c4_n{n}.txt.gz'
        masters[n] = {l.split()[3] for l in gzip.open(f, 'rt') if l[0] != '#'} if os.path.exists(f) else set()
    return masters[n]
committed = set()
for fn in glob.glob(G + 'sizes/pattern/**/new_*deals*.txt', recursive=True):
    for l in open(fn): committed |= {t for t in l.split() if '/' in t}
ladder_done = set()
for rnd in range(1, MAXR + 1):
    before, _ = known_skeletons(); tag = f'_r{rnd}'
    cand, nc = relabel_candidates(rnd)
    subprocess.run(['nice', '-n', '10', 'python3', G + 'relabel_box.py', TH], env=dict(os.environ, TAG=tag, CAND=cand), capture_output=True)
    subprocess.run(['nice', '-n', '10', 'python3', G + 'frame_box.py', TH, FULL, 'all', '0'], env=dict(os.environ, TAG=tag, MAXFRAME='2e7'), capture_output=True)
    mid, reach = known_skeletons()
    # ladder moves on reachable skeletons not yet laddered
    todo = [p for p in reach if p not in ladder_done]; ladder_done |= set(todo); lad = {}
    if todo:
        with Pool(int(TH)) as pool:
            reals = [c[0] for c in pool.imap_unordered(rm.canon, todo) if c]
            jobs = [(m, 'ladder') for r in reals for m in rm.ladder_moves(r)]
            for pos, mv, c in pool.imap_unordered(rm.play, jobs, chunksize=16):
                if not c: continue
                real, s, p = c
                if rm.pack_of(real) != FULL: continue
                key = (len(real) - 1, s)
                if key not in mid and key not in lad: lad[key] = real
    with open(O + f'ladder{tag}_new_skeletons.txt', 'w') as f:
        for (n, s), real in sorted(lad.items()): f.write(f'{FULL}\t{n}\t{s}\t{s.replace("-", "")}\t{real}\n')
    after, _ = known_skeletons(); newsk = after - before
    log(f'round {rnd}: {nc} relabel candidates; new skeletons {len(newsk)} (ladder {len(lad)}); new patterns ' +
        str(sorted({s.replace("-", "") for n, s in newsk} - {s.replace("-", "") for n, s in before})))
    # deals of every new skeleton that reaches (one cycle rewound first)
    newpos = {}
    for fn in glob.glob(G + f'sizes/pattern/**/*{tag}*new_skeletons.txt', recursive=True) + glob.glob(G + f'sizes/pattern/framebox/*{tag}/new_skeletons.txt'):
        for l in open(fn):
            x = l.rstrip('\n').split('\t'); t = [y for y in x if '/' in y and '*' not in y and set(y) <= set('-JQKA/')]
            if t and (len(t[0]) - 1) % 2 == 0: newpos[t[0]] = 1
    tot = collections.Counter(); newd = []
    with Pool(int(TH)) as pool:
        for n, dl, nk in pool.imap_unordered(deals_of, list(newpos)):
            tot['cycles'] += nk; tot['deals'] += len(dl)
            for d in dl:
                if d not in master(n) and d not in committed: committed.add(d); newd.append(f'{n} {d}'); tot[f'new{n}'] += 1
    open(O + f'new_deals{tag}.txt', 'w').write(''.join(x + '\n' for x in newd))
    log(f'round {rnd}: rewound {len(newpos)} new skeletons -> {dict(tot)}; NEW deals {len(newd)}')
    if not newsk: log('closure reached'); break

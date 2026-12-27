"""Rule-based moves on real cycles, all 14 census packs.
 1. Slot exchange to closure: at the canonical position of a cycle, cut the leading hand into blocks ending with the
    cheapest court (each with the blanks before it) and exchange two blocks after the head; every new skeleton found
    is fed back, until no new skeleton appears.
 2. Ladder moves: in the canonical position of every reachable skeleton (and every new one), change two long blank runs
    (length >= 5) by +-3 each, or one by +-6 (sizes stay even; long gaps are quantised mod 3).
New skeletons: one cycle each is rewound completely (reach is a skeleton property); deals are reported at once.
Output sizes/pattern/moves/: new_skeletons.txt (pack n skeleton pattern period move reach deal), cycles_in.txt (input for
fill_new.py), LOG.txt.  Usage: rule_moves.py WORKERS"""
import sys, os, glob, re, collections, time
from multiprocessing import Pool
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fill_new import SC
sys.path.insert(0, SC + '/perm'); from skel import decompose
import process_skeleton as ps
G = os.path.dirname(os.path.abspath(__file__)) + '/'; O = G + 'sizes/pattern/moves/'; os.makedirs(O, exist_ok=True)
C = SC + '/census/call/'
def log(*a):
    s = time.strftime('%H:%M:%S ') + ' '.join(map(str, a)); print(s, flush=True)
    open(O + 'LOG.txt', 'a').write(time.strftime('%Y-%m-%d ') + s + '\n')
def pack_of(pos): return ''.join(sorted(c for c in pos if c in 'JQKA'))
def canon(pos):
    """real-rank canonical position (leader first), skeleton, period; None if no cycle"""
    try:
        a0, b0 = pos.split('/'); D = decompose({'P': a0, 'Q': b0, 'lead': 0})
    except Exception: return None
    fs = set(D['free']); rk = D['rank']; best = None
    for a, b, l in D['seqs']:
        A = ''.join('*' if x in fs else rk[x] for x in a); B = ''.join('*' if x in fs else rk[x] for x in b)
        s = A + '/' + B if l == 0 else B + '/' + A
        if best is None or s < best[0]:
            RA = ''.join(rk[x] for x in a); RB = ''.join(rk[x] for x in b); best = (s, RA + '/' + RB if l == 0 else RB + '/' + RA)
    return best[1], best[0], D['ps']
def slot_moves(real):
    a, b = real.split('/'); end = min(set(c for c in a + b if c in 'JQKA'), key='JQKA'.index)
    bl = re.findall(r'[^%s]*%s' % (end, end), a); t = a[len(''.join(bl)):]; out = []
    for i in range(1, len(bl)):
        for j in range(i + 1, len(bl)):
            q = bl[:]; q[i], q[j] = q[j], q[i]; out.append(''.join(q) + t + '/' + b)
    return out
def ladder_moves(real):
    runs = [(m.start(), m.end()) for m in re.finditer(r'-{5,}', real)]; out = []
    def change(s, r, d):
        st, en = r
        return s[:st] + '-' * (en - st + d) + s[en:] if en - st + d >= 2 else None
    for i, r in enumerate(runs):
        for d in (-6, 6):
            x = change(real, r, d)
            if x: out.append(x)
        for j in range(i + 1, len(runs)):
            for d1 in (-3, 3):
                for d2 in (-3, 3):
                    r2 = runs[j]; x = change(real, r2, d2)          # change the later run first, offsets stay valid
                    if x: x = change(x, r, d1)
                    if x: out.append(x)
    return out
def play(args):
    pos, move = args
    c = canon(pos)
    return (pos, move, c)
def rewind_one(real):
    a, b = real.split('/'); n = len(a) + len(b)
    if n % 2: return real, 'odd', '-'
    st = ps.loop_of((a, b, 0)); deals, complete = ps.rewind(st, n // 2, 120)
    return real, ('deal' if deals else ('no' if complete else 'open')), (sorted(deals)[0] if deals else '-')
if __name__ == '__main__':
    W = int(sys.argv[1])
    known = set(); reach_src = []; src = []
    for f in glob.glob(C + 'skel_*_n*.tsv'):
        pk, n = os.path.basename(f)[5:-4].rsplit('_n', 1); n = int(n); sk = dict(l.rstrip('\n').split('\t') for l in open(f))
        for s in sk.values(): known.add((pk, n, s))
        rep = {}; yes = set()
        for l in open(C + f'{pk}_n{n}.tsv'):
            x = l.rstrip('\n').split('\t'); rep.setdefault(x[-1], x[0])
            if x[1] == 'yes': yes.add(x[-1])
        for sid in sk:
            if sid in rep: src.append(rep[sid]); (reach_src.append(rep[sid]) if sid in yes else None)
    for fn in glob.glob(G + 'sizes/pattern/**/*skeletons*.txt', recursive=True) + [G + 'sizes/pattern/perm_new.txt']:
        for l in open(fn):
            x = l.rstrip('\n').split('\t')
            if len(x) >= 2 and x[0].isdigit(): known.add(('AAAAJJJJKKKKQQQQ', int(x[0]), x[1]))
            elif len(x) >= 3 and x[1].isdigit(): known.add((x[0], int(x[1]), x[2]))
    log(f'start: {len(src)} census cycles ({len(reach_src)} reachable), {len(known)} known skeletons')
    new = {}                                                     # (pack, n, skel) -> (real, period, move)
    with Pool(W) as pool:
        reals = [c[0] for c in pool.imap_unordered(canon, src, chunksize=32) if c]
        log(f'canonical positions: {len(reals)}')
        # 1. slot exchange to closure
        front = reals; rnd = 0
        while front:
            rnd += 1; jobs = [(m, 'slot') for r in front for m in slot_moves(r)]; nxt = []; cyc = 0
            for pos, mv, c in pool.imap_unordered(play, jobs, chunksize=32):
                if not c: continue
                cyc += 1; real, s, p = c; key = (pack_of(real), len(real) - 1, s)
                if key in known: continue
                known.add(key); new[key] = (real, p, f'slot r{rnd}'); nxt.append(real)
            log(f'slot round {rnd}: {len(jobs)} exchanges, {cyc} cycles, {len(nxt)} new skeletons'); front = nxt
        # 2. ladder moves on reachable skeletons, then on everything new, to closure
        rs = [c[0] for c in pool.imap_unordered(canon, reach_src, chunksize=32) if c]
        front = rs + [v[0] for v in new.values()]; rnd = 0
        while front and rnd < 4:
            rnd += 1; jobs = [(m, 'ladder') for r in front for m in ladder_moves(r)]; nxt = []; cyc = 0
            for pos, mv, c in pool.imap_unordered(play, jobs, chunksize=32):
                if not c: continue
                cyc += 1; real, s, p = c; key = (pack_of(real), len(real) - 1, s)
                if key in known: continue
                known.add(key); new[key] = (real, p, f'ladder r{rnd}'); nxt.append(real)
            log(f'ladder round {rnd}: {len(jobs)} moves, {cyc} cycles, {len(nxt)} new skeletons'); front = nxt
        # rewind one cycle per new skeleton
        log(f'{len(new)} new skeletons; rewinding one cycle of each')
        res = {r: (rr, d) for r, rr, d in pool.imap_unordered(rewind_one, [v[0] for v in new.values()], chunksize=1)}
    cnt = collections.Counter(); deals = 0
    with open(O + 'new_skeletons.txt', 'w') as f, open(O + 'cycles_in.txt', 'w') as g:
        f.write('# pack n skeleton pattern period move reach deal\n')
        for (pk, n, s), (real, p, mv) in sorted(new.items()):
            rr, d = res[real]; cnt[(mv.split()[0], rr)] += 1; deals += rr == 'deal'
            f.write(f'{pk}\t{n}\t{s}\t{s.replace("-", "")}\t{p}\t{mv}\t{rr}\t{d}\n')
            g.write(f'{real} {pk} {n} {p} {"deal" if rr == "deal" else rr}\n')
    log(f'done: new skeletons by move and reach {dict(cnt)}; skeletons with equal deals {deals}')

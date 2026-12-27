"""Deals by relabelling (L4): for every reachable skeleton, take its certificate deal, find the free courts of the
final cycle and their d(c), and relabel them with every placement allowed by L3 (same multiset of ranks, pen > d(c)).
Each relabelled deal is replayed (must be infinite) and compared with every deal list of the repository (both hand
orders). Output: relabel_NEW.txt (pack n deal skeleton), relabel_stats.txt. Light: 4 processes."""
import sys, os, glob, gzip, time, collections
import multiprocessing as mp
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import trans as T
REPO = T.REPO
PEN = T.PEN


def free_info(deal):
    """free courts (deal positions) of the final cycle and d(c), via the labelled replay of trans.analyse"""
    p, q = deal.split('/')
    rank = list(p + q); h0 = [list(range(len(p))), list(range(len(p), len(p) + len(q)))]
    h = [x[:] for x in h0]; mover = 0; seen = {}; t = 0
    while True:
        s = (''.join(rank[c] for c in h[0]), ''.join(rank[c] for c in h[1]), mover)
        if s in seen: i = seen[s]; per = t - i; break
        seen[s] = t
        w, pile = T.trick(h, mover, rank, None, None, None)
        if w is None: return None
        h[w] += pile; mover = w; t += 1
        if not h[0] or not h[1]: return None
    h = [x[:] for x in h0]; mover = 0; tp, td = {}, set()
    for _ in range(i):
        w, pile = T.trick(h, mover, rank, tp, td, tp); h[w] += pile; mover = w
    entry = (tuple(h[0]), tuple(h[1]), mover); cp, cd = {}, set(); n = 0
    while True:
        for _ in range(per):
            w, pile = T.trick(h, mover, rank, cp, cd, cp); h[w] += pile; mover = w
        n += 1
        if (tuple(h[0]), tuple(h[1]), mover) == entry or n > 5000: break
    free = sorted(c for c in cp if c not in cd)
    if any(c in td or tp.get(c, 0) > cp[c] for c in free): return 'fails'
    return free, {c: cp[c] for c in free}


def placements(free, d, ranks):
    """distinct assignments of the multiset ranks to free with PEN > d"""
    cnt = collections.Counter(ranks); out = []; cur = {}
    def rec(k):
        if k == len(free): out.append(dict(cur)); return
        c = free[k]
        for r in list(cnt):
            if cnt[r] and PEN[r] > d[c]:
                cnt[r] -= 1; cur[c] = r; rec(k + 1); cnt[r] += 1
    rec(0); return out


def job(item):
    pack, n, sid, deal, frac = item
    import random; rnd = random.Random(hash(deal) & 0xffffffff)
    fi = free_info(deal)
    if fi is None or fi == 'fails': return pack, n, sid, deal, fi, []
    free, d = fi
    s = list(deal.replace('/', ''))
    res = []
    for pl in placements(free, d, [s[c] for c in free]):
        t = s[:]
        for c, r in pl.items(): t[c] = r
        x = ''.join(t); x = x[:n // 2] + '/' + x[n // 2:]
        if frac >= 1 or rnd.random() < frac: inf = T.analyse(x) is not None
        else: inf = None                       # not replayed (L4 guarantees it); counted as unchecked
        res.append((x, inf))
    return pack, n, sid, deal, len(free), res


def known_deals(groups):
    rx = set('-JQKA/'); K = collections.defaultdict(set)
    files = (glob.glob(f'{REPO}/results/**/*.txt.gz', recursive=True) + glob.glob(f'{REPO}/results/**/*.txt', recursive=True)
             + glob.glob(f'{REPO}/code/linux/**/*.txt', recursive=True) + glob.glob(f'{REPO}/code/gpu_bmn/**/*.txt', recursive=True))
    files = [f for f in files if 'cycle_bank' not in f]
    for f in files:
        op = gzip.open if f.endswith('.gz') else open
        try:
            for l in op(f, 'rt'):
                for w in l.split():
                    if '/' not in w or not set(w) <= rx: continue
                    a, _, b = w.partition('/')
                    if len(a) != len(b) or '/' in b: continue
                    g = (''.join(sorted(c for c in a + b if c != '-')), len(a + b))
                    if g in groups: K[g].add(a + b)
        except Exception as e:
            print('skip', f, e, file=sys.stderr)
    return K


def main():
    D = os.path.dirname(os.path.abspath(__file__))
    items = [tuple(l.rstrip('\n').split('\t')) for l in open(f'{D}/trans_ok.tsv')]
    items += [(x[0], x[1], x[2], x[4][:int(x[1]) // 2] + '/' + x[4][int(x[1]) // 2:])
              for x in (l.rstrip('\n').split('\t') for l in open(f'{D}/nodeal_result.tsv')) if x[3] == 'ok']
    big = lambda p, n: p == 'AAAAJJJJKKKKQQQQ' and n <= 36       # Jack-only regime: 1.9M placements, replay a 1% sample
    items = [(p, int(n), s, d, 0.01 if big(p, int(n)) else 1.0) for p, n, s, d in items]
    pats = collections.defaultdict(set)
    for l in open(f'{REPO}/results/INFINITE_PATTERNS_JACK_ONLY.txt'):
        x = l.split()
        if len(x) >= 4 and not l.startswith('#'): pats[(int(x[0]), int(x[1]))].add(x[3].replace('/', ''))
    groups = {(p, n) for p, n, s, d, f in items}
    t0 = time.time(); K = known_deals(groups)
    print(f'{len(items)} skeletons; known deals loaded for {len(K)} groups ({sum(map(len, K.values()))}) in {time.time() - t0:.0f}s', flush=True)
    st = collections.Counter(); newg = collections.Counter(); fout = open(f'{D}/relabel_NEW.txt', 'w')
    with mp.Pool(4) as pool:
        for pack, n, sid, deal, nf, res in pool.imap_unordered(job, items, chunksize=4):
            if not res: st[f'skipped ({nf})'] += 1; continue
            st['skeletons'] += 1
            for x, inf in res:
                st['relabelled deals'] += 1
                if inf is False: st['NOT INFINITE (lemma violated!)'] += 1; continue
                st['replayed infinite' if inf else 'not replayed (sample only)'] += 1
                y = x.replace('/', ''); h = n // 2
                c = collections.Counter(pack); full = len(set(c.values())) == 1 and len(c) == 4
                msk = lambda z: ''.join('H' if ch in 'QKA' else ch for ch in z)
                if y in K[(pack, n)] or (y[h:] + y[:h]) in K[(pack, n)]: st['already listed'] += 1
                elif full and (msk(y) in pats[(c['J'], n)] or msk(y[h:] + y[:h]) in pats[(c['J'], n)]): st['in a Jack-only pattern'] += 1
                else:
                    st['NEW'] += 1; newg[(pack, n)] += 1; fout.write(f'{pack} {n} {x} {sid}\n')
    fout.close()
    with open(f'{D}/relabel_stats.txt', 'w') as f:
        f.write(f'{dict(st)}\nNEW by pack/size: {dict(sorted(newg.items(), key=lambda kv: -kv[1]))}\n')
    print(open(f'{D}/relabel_stats.txt').read(), f'{time.time() - t0:.0f}s')


if __name__ == '__main__':
    main()

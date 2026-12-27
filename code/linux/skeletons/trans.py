"""Transient exchange lemma, verification on the bank (2026-11-21).

LEMMA. Let D be a deal whose game enters the cycle C. Call a court x of C free if it never completes its payment
inside the cycle, and let d(x) be the most blanks paid to x inside the cycle. If during the transient (the tricks
before the cycle is entered) every free court x also never completes its payment and is paid at most d(x) blanks,
then changing the ranks of the free courts in D to any ranks r'(x) with penalty > d(x) gives a deal D' whose game is
the same card by card (no step of play reads the rank of a court except through 'is the payment complete'), so D'
enters the cycle C' = C with the new ranks. Hence: ONE such deal for a skeleton proves that EVERY placement of the
skeleton allowed by the closure (penalty > d(x) for each free court) is reachable, by an explicit deal.

This script, for every reachable skeleton of the census (88 mixed pack/size groups), looks for one deal that meets
the condition. Deals: all known deal files (any equal position; pack and size are read from the deal itself).
Output: trans_ok.tsv (pack n sid deal), trans_stats.txt, trans.log. Light: WORKERS processes (default 4).
Usage: trans.py [WORKERS] [CAP_PER_GROUP]"""
import sys, os, glob, gzip, time, random, collections
import multiprocessing as mp
SC = '/tmp/bmn_scratch'
REPO = './'
sys.path.insert(0, f'{SC}/census'); sys.argv_saved = list(sys.argv)
PEN = {'J': 1, 'Q': 2, 'K': 3, 'A': 4}
OUT = f'{SC}/trans'


def trick(h, mover, rank, paid, done, record):
    """play one trick from hands h (lists of card ids), mover; returns (winner, pile). Updates paid/done if record."""
    pile = []; owed = 1; pay = False; active = None
    while owed > 0:
        if not h[mover]: return None, pile
        c = h[mover].pop(0); pile.append(c); r = rank[c]
        if r in PEN:
            active = c; owed = PEN[r]; pay = True; mover ^= 1
            if record is not None: record[c] = max(record.get(c, 0), 0)
        elif pay:
            owed -= 1
            if record is not None: record[active] = max(record.get(active, 0), PEN[rank[active]] - owed)
            if owed == 0 and record is not None: done.add(active)
        else:
            mover ^= 1
    return mover ^ 1, pile


def analyse(deal):
    p, q = deal.split('/')
    rank = list(p + q); h0 = [list(range(len(p))), list(range(len(p), len(p) + len(q)))]
    # phase 1: rank-level states -> entry trick i and period
    h = [x[:] for x in h0]; mover = 0; seen = {}; t = 0
    while True:
        s = (''.join(rank[c] for c in h[0]), ''.join(rank[c] for c in h[1]), mover)
        if s in seen: i = seen[s]; per = t - i; break
        seen[s] = t
        w, pile = trick(h, mover, rank, None, None, None)
        if w is None or not h[0] and not h[1]: return None
        h[w] += pile; mover = w; t += 1
        if not h[0] or not h[1]: return None
        if t > 200000: return None
    # phase 2: labelled replay: transient stats, then cycle stats until the labelled state repeats
    h = [x[:] for x in h0]; mover = 0; tp, td = {}, set()
    for _ in range(i):
        w, pile = trick(h, mover, rank, tp, td, tp)
        h[w] += pile; mover = w
    entry = (tuple(h[0]), tuple(h[1]), mover)
    a, b = entry[0], entry[1]
    key = (''.join(rank[c] for c in (a if mover == 0 else b)) + '/' + ''.join(rank[c] for c in (b if mover == 0 else a)))
    cp, cd = {}, set(); n = 0
    while True:
        for _ in range(per):
            w, pile = trick(h, mover, rank, cp, cd, cp)
            h[w] += pile; mover = w
        n += 1
        if (tuple(h[0]), tuple(h[1]), mover) == entry or n > 5000: break
    free = [c for c in cp if c not in cd]                       # courts in the cycle that never complete
    bad = [c for c in free if c in td or tp.get(c, 0) > cp[c]]   # transient breaks the condition
    worst = max([tp.get(c, 0) - cp[c] for c in free], default=0)
    return key, i, len(free), len(bad), worst, any(c in td for c in free)


def work(item):
    pack, n, deal = item
    r = analyse(deal)
    if r is None: return pack, n, deal, None
    from census_all import work as cwork
    key, i, nfree, nbad, worst, compl = r
    sid = cwork(key)[5]
    return pack, n, deal, (sid, i, nfree, nbad, worst, compl)


def deals_by_group(cap):
    rx = set('-JQKA')
    g = collections.defaultdict(list)
    files = (glob.glob(f'{REPO}/results/decks/*.txt.gz') + glob.glob(f'{REPO}/results/standard_pack/*.txt')
             + glob.glob(f'{REPO}/results/reduced_packs/**/*.txt', recursive=True)
             + glob.glob(f'{REPO}/code/linux/bank_reach/*deals*.txt')
             + glob.glob(f'{REPO}/code/linux/skeletons/*DEALS*.txt'))
    for f in files:
        op = gzip.open if f.endswith('.gz') else open
        try:
            for l in op(f, 'rt'):
                for w in l.split():
                    if '/' not in w or not set(w) <= rx | {'/'}: continue
                    p, _, q = w.partition('/')
                    if len(p) != len(q) or '/' in q: continue
                    pack = ''.join(sorted(c for c in p + q if c != '-')); n = len(p + q)
                    lst = g[(pack, n)]
                    if len(lst) < cap * 4: lst.append(p + '/' + q)
        except Exception as e:
            print('skip', f, e, file=sys.stderr)
    return g


def main():
    workers = int(sys.argv[1]) if len(sys.argv) > 1 else 4
    cap = int(sys.argv[2]) if len(sys.argv) > 2 else 3000
    log = open(f'{OUT}/trans.log', 'a')
    L = lambda s: (log.write(f'{time.strftime("%H:%M:%S")} {s}\n'), log.flush())
    reach = collections.defaultdict(set)
    for f in glob.glob(f'{SC}/census/call/*_n*.tsv'):
        if os.path.basename(f).startswith('skel_'): continue
        pack, n = os.path.basename(f)[:-4].rsplit('_n', 1)
        for l in open(f):
            x = l.rstrip('\n').split('\t')
            if len(x) >= 7 and x[1] == 'yes': reach[(pack, int(n))].add(x[6])
    L(f'reachable skeletons: {sum(len(v) for v in reach.values())} in {len(reach)} groups')
    g = deals_by_group(cap)
    L(f'deals read: {sum(len(v) for v in g.values())} in {len(g)} groups')
    items = []
    for k in reach:
        v = list(dict.fromkeys(g.get(k, []))); random.Random(1).shuffle(v)
        items += [(k[0], k[1], d) for d in v[:cap]]
    random.Random(2).shuffle(items)
    L(f'{len(items)} deals to analyse, {workers} workers')
    ok = {}; seen_sk = collections.defaultdict(lambda: [0, 0]); st = collections.Counter(); worstc = collections.Counter()
    t0 = time.time()
    with mp.Pool(workers) as pool, open(f'{OUT}/trans_ok.tsv', 'w') as fo:
        for j, (pack, n, deal, r) in enumerate(pool.imap_unordered(work, items, chunksize=16)):
            if r is None: st['not infinite'] += 1; continue
            sid, i, nfree, nbad, worst, compl = r
            k = (pack, n, sid)
            if sid not in reach[(pack, n)]: st['skeleton not in census reachable set'] += 1; continue
            seen_sk[k][0] += 1; st['deals'] += 1
            if nbad == 0:
                seen_sk[k][1] += 1; st['deals meeting the condition'] += 1
                if k not in ok: ok[k] = deal; fo.write(f'{pack}\t{n}\t{sid}\t{deal}\n'); fo.flush()
            else:
                st['deals breaking it'] += 1; st['  of them a free court completes in the transient'] += compl
                worstc[worst] += 1
            if (j + 1) % 20000 == 0:
                L(f'{j + 1}/{len(items)}, skeletons met {len(seen_sk)}, proven {len(ok)}, {time.time() - t0:.0f}s')
    total = sum(len(v) for v in reach.values())
    met = set(seen_sk); unproven = [k for k in met if k not in ok]; unseen = [(p, n, s) for (p, n), v in reach.items() for s in v if (p, n, s) not in met]
    with open(f'{OUT}/trans_stats.txt', 'w') as f:
        f.write(f'reachable skeletons {total}; met by a known deal {len(met)}; proven by the lemma (one deal meets the condition) {len(ok)}; '
                f'met but no deal meets it {len(unproven)}; no deal in the files {len(unseen)}\n{dict(st)}\n'
                f'deals breaking it, by worst excess (transient paid - d): {dict(sorted(worstc.items()))}\n')
        for k in unproven: f.write(f'UNPROVEN {k} deals {seen_sk[k][0]}\n')
        for k in unseen: f.write(f'NODEAL {k}\n')
    L(open(f'{OUT}/trans_stats.txt').readline().strip()); L('all finished')


if __name__ == '__main__':
    main()

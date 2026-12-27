"""L4 deals by relabelling, extended to the 651 pack/size groups whose bank cycles are ALL reachable (not in the census
of the 88 mixed groups). Per group: skeleton of every reachable cycle; one cycle per skeleton rewound to equal deals;
first deal meeting the L4 condition = certificate; relabelled into every allowed placement; every relabelled deal
replayed; compared with all repository deal lists (both hand orders) and Jack-only patterns.
Output: ext_NEW.txt (pack n deal skeleton), ext_stats.txt. 4 processes."""
import sys, os, collections, time
import multiprocessing as mp
D = os.path.dirname(os.path.abspath(__file__))
SC = '/tmp/bmn_scratch'
sys.path.insert(0, D); sys.path.insert(0, f'{SC}/census'); sys.path.insert(0, './code/gpu_bmn')
sys.argv_keep = sys.argv; sys.argv = ['x', '1']
import census_all as C
sys.argv = sys.argv_keep
import trans as T, relabel as R, process_skeleton as ps


def sk(item):
    key, pack, n = item
    try: return key, pack, n, C.work(key)[5]
    except Exception: return key, pack, n, None


def cert(item):
    pack, n, sid, keys = item
    for key in keys[:3]:
        p, q = key.split('/'); st = ps.loop_of((p, q, 0))
        if not st: continue
        dl, comp = ps.rewind(st, n // 2, 60)
        for d in sorted(dl)[:50]:
            x = d[:n // 2] + '/' + d[n // 2:]
            r = T.analyse(x)
            if r and r[3] == 0: return pack, n, sid, x, len(dl)
        if dl: return pack, n, sid, 'FAILS', len(dl)
    return pack, n, sid, None, 0


def main():
    lab = C.labels()
    g = collections.defaultdict(collections.Counter)
    for k, (p, n, r) in lab.items(): g[(p, n)][r] += 1
    pure = {k for k, v in g.items() if v['yes'] and not v['no']}
    items = [(k, p, n) for k, (p, n, r) in lab.items() if (p, n) in pure and r == 'yes']
    t0 = time.time(); log = open(f'{D}/ext.log', 'w')
    L = lambda s: (log.write(f'{time.strftime("%H:%M:%S")} {s}\n'), log.flush(), print(s, flush=True))
    L(f'{len(pure)} all-reachable groups, {len(items)} cycles')
    skel = collections.defaultdict(list)
    with mp.Pool(4) as pool:
        for key, p, n, sid in pool.imap_unordered(sk, items, chunksize=64):
            if sid: skel[(p, n, sid)].append(key)
    L(f'{len(skel)} skeletons, {time.time() - t0:.0f}s')
    certs = {}; st = collections.Counter()
    with mp.Pool(4) as pool:
        for p, n, sid, x, nd in pool.imap_unordered(cert, [(p, n, s, v) for (p, n, s), v in skel.items()]):
            if x is None: st['skeleton without equal deal from rewind'] += 1
            elif x == 'FAILS': st['skeleton whose deals all FAIL the L4 condition'] += 1
            else: certs[(p, n, sid)] = x; st['certified skeletons'] += 1
    L(f'certificates: {dict(st)}, {time.time() - t0:.0f}s')
    K = R.known_deals({(p, n) for p, n, s in certs})
    pats = collections.defaultdict(set)
    for l in open('./results/INFINITE_PATTERNS_JACK_ONLY.txt'):
        x = l.split()
        if len(x) >= 4 and not l.startswith('#'): pats[(int(x[0]), int(x[1]))].add(x[3].replace('/', ''))
    msk = lambda z: ''.join('H' if ch in 'QKA' else ch for ch in z)
    newg = collections.Counter(); fo = open(f'{D}/ext_NEW.txt', 'w')
    with mp.Pool(4) as pool:
        for pack, n, sid, deal, nf, res in pool.imap_unordered(R.job, [(p, n, s, x, 1.0) for (p, n, s), x in certs.items()], chunksize=4):
            for x, inf in res:
                st['relabelled deals'] += 1
                if inf is False: st['NOT INFINITE (lemma violated!)'] += 1; continue
                y = x.replace('/', ''); h = n // 2
                c = collections.Counter(pack); full = len(c) == 4 and len(set(c.values())) == 1
                if y in K[(pack, n)] or (y[h:] + y[:h]) in K[(pack, n)]: st['already listed'] += 1
                elif full and (msk(y) in pats[(c['J'], n)] or msk(y[h:] + y[:h]) in pats[(c['J'], n)]): st['in a Jack-only pattern'] += 1
                else:
                    st['NEW'] += 1; newg[(pack, n)] += 1; fo.write(f'{pack} {n} {x} {sid}\n')
    fo.close()
    with open(f'{D}/ext_stats.txt', 'w') as f:
        f.write(f'{dict(st)}\nNEW by pack/size: {dict(sorted(newg.items(), key=lambda kv: -kv[1]))}\n')
    L(open(f'{D}/ext_stats.txt').read() + f' {time.time() - t0:.0f}s')


if __name__ == '__main__':
    main()

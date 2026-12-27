"""Neighbourhood search around the reachable and near-even unreachable 52-card skeletons.
One change of the skeleton position (move one card within its hand by <= 8 places; move one blank to the other hand;
swap the ranks of two fixed courts), then every placement of the free courts, played to a cycle. Cycles not in the census
are rewound completely; a reachable one is a new standard-pack deal. Usage: neigh.py WORKERS. Output: neigh_cycles.txt,
neigh_rewind.txt, neigh_deals.txt, neigh.log."""
import sys, collections, itertools, time, random
import multiprocessing as mp
SC = '/tmp/bmn_scratch'
REPO = './'
sys.path.insert(0, f'{REPO}/code/gpu_bmn')
import process_skeleton as ps

FULL = collections.Counter({'J': 4, 'Q': 4, 'K': 4, 'A': 4})
LOG = open('neigh.log', 'a')


def log(s):
    LOG.write(f'{time.strftime("%H:%M:%S")} {s}\n'); LOG.flush()


def canon(st):
    k = min(((a, b) if p == 0 else (b, a)) for a, b, p in st)
    return k[0] + '/' + k[1]


def free_multiset(s):
    used = collections.Counter(c for c in s if c in 'JQKA')
    rest = FULL - used
    return ''.join(sorted(rest.elements()))


def placements(n_star, ms):
    return set(itertools.permutations(ms)) if n_star == len(ms) else set()


def mutations(A, B):
    out = {(A, B)}
    for which in (0, 1):
        h = [A, B][which]
        for i in range(len(h)):
            for j in range(max(0, i - 8), min(len(h) - 1, i + 8) + 1):
                if i == j: continue
                c = h[i]; r = h[:i] + h[i + 1:]; h2 = r[:j] + c + r[j:]
                out.add((h2, B) if which == 0 else (A, h2))
    for src, dst in ((0, 1), (1, 0)):
        hs, hd = [A, B][src], [A, B][dst]
        for i, c in enumerate(hs):
            if c != '-': continue
            r = hs[:i] + hs[i + 1:]
            if not r: continue
            for j in range(len(hd) + 1):
                h2 = hd[:j] + '-' + hd[j:]
                out.add((r, h2) if src == 0 else (h2, r))
    s = A + '/' + B
    pos = [i for i, c in enumerate(s) if c in 'QKA']
    for i, j in itertools.combinations(pos, 2):
        if s[i] != s[j]:
            t = list(s); t[i], t[j] = t[j], t[i]; a, b = ''.join(t).split('/'); out.add((a, b))
    return out


def work(item):
    A, B = item
    ms = free_multiset(A + B)
    n_star = (A + B).count('*')
    found = {}
    if n_star != len(ms):
        return found
    for f in placements(n_star, ms):
        it = iter(f)
        a = ''.join(next(it) if c == '*' else c for c in A)
        b = ''.join(next(it) if c == '*' else c for c in B)
        if not a or not b: continue
        st = ps.loop_of((a, b, 0))
        if st:
            found[canon(st)] = len(st)
    return found


def rew(key):
    a, b = key.split('/')
    st = ps.loop_of((a, b, 0))
    dl, comp = ps.rewind(st, 26, 120)
    return key, comp, sorted(dl)


def main():
    workers = int(sys.argv[1])
    rows = [l.rstrip('\n').split('\t') for l in open(f'{SC}/census/census_done.tsv')]
    sk = dict(l.rstrip('\n').split('\t') for l in open(f'{SC}/census/skeletons.tsv'))
    by = collections.defaultdict(list)
    for r in rows: by[r[6]].append(r)
    chosen = []
    for s, v in by.items():
        closest = max(int(x[5]) for x in v); reach = v[0][1]
        if reach == 'yes' or closest >= 18:
            chosen.append((s, reach, closest))
    cen = set()
    for l in open(f'{REPO}/results/standard_pack/deals_52_all.txt'):
        d = l.strip().replace('/', '')
        if d: cen.add(canon(ps.loop_of((d[:26], d[26:], 0))))
    known52 = {l.strip().replace('/', '') for l in open(f'{REPO}/results/standard_pack/deals_52_all.txt') if '/' in l}
    items = set()
    for s, reach, closest in chosen:
        A, B = sk[s].split('/')
        items |= mutations(A, B)
    items = sorted(items); random.Random(1).shuffle(items)
    log(f'{len(chosen)} skeletons ({sum(r == "yes" for _, r, _ in chosen)} reachable), {len(items)} distinct variants')
    allc = {}; t0 = time.time()
    with mp.Pool(workers) as pool:
        for i, found in enumerate(pool.imap_unordered(work, items, chunksize=8)):
            allc.update(found)
            if (i + 1) % 5000 == 0:
                log(f'  variants {i + 1}/{len(items)}, cycles {len(allc)}, not in census {sum(1 for c in allc if c not in cen)}, {time.time() - t0:.0f}s')
    newc = [c for c in allc if c not in cen]
    log(f'variants done: {len(allc)} distinct cycles, {len(allc) - len(newc)} in the census, {len(newc)} not in the census')
    with open('neigh_cycles.txt', 'w') as f:
        for c in allc: f.write(f'{c} {allc[c]} {"census" if c in cen else "other"}\n')
    reach = 0; newdeals = 0
    with mp.Pool(workers) as pool, open('neigh_rewind.txt', 'w') as fr, open('neigh_deals.txt', 'w') as fd:
        for key, comp, dl in pool.imap_unordered(rew, newc, chunksize=4):
            fr.write(f'{key} {"complete" if comp else "cut"} {len(dl)}\n')
            if dl:
                reach += 1
                for d in dl:
                    tag = 'known' if d in known52 else 'NEW'
                    newdeals += tag == 'NEW'
                    fd.write(f'{key} {d[:26]}/{d[26:]} {tag}\n')
                fd.flush()
    log(f'rewinds: {len(newc)} cycles not in the census, reachable {reach}, NEW standard deals {newdeals}')
    log('all finished')


if __name__ == '__main__':
    main()

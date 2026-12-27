"""Steps 1-2: backward profile of one cycle per skeleton (reachable, the 2 exceptions, the period-29 near misses).
Per depth: number of new positions, best balance (largest smaller hand) among them; depth where backward play dies."""
import sys, collections, random
sys.path.insert(0, './code/gpu_bmn')
import process_skeleton as ps

rows = [l.rstrip('\n').split('\t') for l in open('census_done.tsv')]
by = collections.defaultdict(list)
for r in rows:
    by[r[6]].append(r)


def info(v):
    return dict(reach=v[0][1], ps=int(v[0][2]), nfree=len(v[0][3]) if v[0][3] != '-' else 0, dmax=int(v[0][4]),
                closest=max(int(x[5]) for x in v), n=len(v))


groups = collections.defaultdict(list)
for s, v in by.items():
    I = info(v)
    rule = I['closest'] >= 18 and I['dmax'] == 1
    if I['reach'] == 'yes':
        groups['reachable'].append(s)
    elif rule:
        groups['EXCEPTION'].append(s)
    elif I['closest'] >= 18 and I['ps'] == 29:
        groups['period29'].append(s)
    elif I['closest'] >= 18:
        groups['near-even other'].append(s)
random.seed(3)
lop = [s for s, v in by.items() if info(v)['closest'] <= 13]
groups['lopsided (sample)'] = random.sample(lop, 6)


def profile(key, maxdepth=40, cap=300000):
    p, q = key.split('/')
    st = ps.loop_of((p, q, 0))
    frontier = set(st); seen = set(frontier)
    prof = []
    for d in range(1, maxdepth + 1):
        nxt = set()
        for s in frontier:
            for x in ps.predecessors(s):
                if x not in seen:
                    seen.add(x); nxt.add(x)
        if not nxt:
            return prof, d - 1, 'dies'
        prof.append((len(nxt), max(min(len(a), len(b)) for a, b, _ in nxt)))
        frontier = nxt
        if len(seen) > cap:
            return prof, d, 'cap'
    return prof, maxdepth, 'depth'


for g in ('reachable', 'EXCEPTION', 'period29', 'near-even other', 'lopsided (sample)'):
    print(f'\n=== {g}: {len(groups[g])} skeletons')
    deaths = collections.Counter(); best = collections.Counter()
    for i, s in enumerate(groups[g]):
        v = by[s]; I = info(v)
        key = max(v, key=lambda x: int(x[5]))[0]          # the cycle of this skeleton closest to even
        prof, depth, how = profile(key)
        bal = max([b for _, b in prof] + [I['closest']])
        deaths[(how, depth)] += 1; best[bal] += 1
        if g in ('EXCEPTION',) or i < 3:
            print(f"  skel period {I['ps']}, free {I['nfree']}, dmax {I['dmax']}, closest {I['closest']}, cycles {I['n']}: "
                  f"backward play {how} at depth {depth}; best balance per depth {[b for _, b in prof][:12]}; sizes {[n for n, _ in prof][:8]}")
    print('  (end, depth) ->', sorted(deaths.items())); print('  best balance ever reached ->', sorted(best.items()))

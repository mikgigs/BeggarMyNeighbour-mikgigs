import collections, glob
D = '/tmp/bmn_scratch/phases/'
PATS = None; par = {}
def f(x):
    while par.setdefault(x, x) != x: par[x] = par[par[x]]; x = par[x]
    return x
cnt = collections.Counter(); canon_miss = 0; cyc = 0; reach = collections.Counter()
sizes = collections.defaultdict(set); co = collections.Counter()
for fn in sorted(glob.glob(D + 'out*.txt')):
    for l in open(fn):
        if l.startswith('#PATS'): PATS = l.split()[1:]; continue
        a, b = l.split('|'); n, key, c = a.split(); ids = list(map(int, b.split())); cyc += 1
        if int(c) < 0: canon_miss += 1
        for i in ids: f(i); cnt[i] += 1; sizes[i].add(int(n))
        for i in ids[1:]: par[f(i)] = f(ids[0])
        co[len(ids)] += 1
groups = collections.defaultdict(list)
for i in range(len(PATS)): groups[f(i)].append(i)
G = sorted(groups.values(), key=lambda g: -len(g))
print(f'cycles {cyc}; canonical (smallest-position) word not an exact known pattern: {canon_miss}')
print('known patterns seen per cycle:', dict(sorted(co.items())))
print(f'{len(PATS)} patterns -> {len(G)} groups (patterns linked when one cycle shows both); never seen as a phase word: {sum(1 for i in range(len(PATS)) if cnt[i] == 0)}')
with open(D + 'groups.txt', 'w') as o:
    for k, g in enumerate(G):
        ss = sorted(set().union(*[sizes[i] for i in g])) if any(sizes[i] for i in g) else []
        o.write(f'group {k + 1}: {len(g)} patterns, sizes {ss[0] if ss else "-"}-{ss[-1] if ss else "-"}\n')
        for i in sorted(g, key=lambda i: -cnt[i]): o.write(f'   {PATS[i]:24s} cycles {cnt[i]:8d}  sizes {min(sizes[i]) if sizes[i] else "-"}-{max(sizes[i]) if sizes[i] else "-"}\n')
print(open(D + 'groups.txt').read()[:6000])

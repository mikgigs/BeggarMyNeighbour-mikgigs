"""Step 2: pattern graph over block words. Operations: P swap two blocks (split kept); S change the split;
R relabel Q/K/A (5 non-identity permutations); F one court working<->free (rank -> * or * -> Q/K/A); T change the
first-hand tail to another known tail. Components of the 136 known patterns under one operation; holes = legal
one-operation neighbours that are not known, with the operations and parents that reach them.
Outputs comps.txt, holes.tsv (word, ops, parents, nparents, smallest parent size, parents' sizes)."""
import json, collections, itertools
rows = json.load(open('pats.json')); R = {r['p']: r for r in rows}
T = sorted({r['tA'] for r in rows})
def parts(p):
    a, b = p.split('/'); sa = a.split('J'); sb = b.split('J')
    return sa[:-1], sb[:-1], sa[-1]
def build(bl, k, t):
    return ''.join(x + 'J' for x in bl[:k]) + t + '/' + ''.join(x + 'J' for x in bl[k:])
def legal(w):
    s = w.replace('J', '').replace('/', ''); c = collections.Counter(s)
    return len(s) == 12 and c['Q'] <= 4 and c['K'] <= 4 and c['A'] <= 4 and w.count('J') == 4 and not w.split('/')[1].rstrip('J') != w.split('/')[1][:-1] if w.split('/')[1] else False
def neigh(p):
    A, Bb, t = parts(p); bl = A + Bb; k = len(A); out = []
    for i, j in itertools.combinations(range(4), 2):
        if bl[i] != bl[j]:
            x = list(bl); x[i], x[j] = x[j], x[i]; out.append(('P', build(x, k, t)))
    for k2 in (1, 2, 3):
        if k2 != k: out.append(('S', build(bl, k2, t)))
    for perm in itertools.permutations('QKA'):
        if perm == ('Q', 'K', 'A'): continue
        m = dict(zip('QKA', perm)); out.append(('R', ''.join(m.get(c, c) for c in p)))
    for i, c in enumerate(p):
        if c in 'QKA': out.append(('F', p[:i] + '*' + p[i + 1:]))
        elif c == '*':
            for r in 'QKA': out.append(('F', p[:i] + r + p[i + 1:]))
    for t2 in T:
        if t2 != t: out.append(('T', build(bl, k, t2)))
    return [(o, w) for o, w in out if w != p and legal(w)]
par = {p: p for p in R}
def find(x):
    while par[x] != x: par[x] = par[par[x]]; x = par[x]
    return x
holes = collections.defaultdict(lambda: [set(), set()]); edge_ops = collections.Counter()
for p in R:
    for o, w in neigh(p):
        if w in R: par[find(p)] = find(w); edge_ops[o] += 1
        else: holes[w][0].add(o); holes[w][1].add(p)
comps = collections.defaultdict(list)
for p in R: comps[find(p)].append(p)
C = sorted(comps.values(), key=len, reverse=True)
print('edges between known patterns by operation:', dict(edge_ops))
print('components:', len(C), 'sizes', [len(c) for c in C][:20])
with open('comps.txt', 'w') as f:
    for c in C:
        s52 = sum(52 in R[p]['sizes'] for p in c); f.write(f'# {len(c)} patterns, {s52} at 52\n' + ''.join(f'{p}\t{min(R[p]["sizes"]) if R[p]["sizes"] else "-"}-{max(R[p]["sizes"]) if R[p]["sizes"] else "-"}\tw={R[p]["w"]}\n' for p in sorted(c)))
for c in C[:8]:
    s52 = sum(52 in R[p]['sizes'] for p in c); print(f'  {len(c):3d} patterns ({s52} at 52), e.g. {sorted(c)[:3]}')
H = []
for w, (ops, ps) in holes.items():
    sz = [min(R[p]['sizes']) for p in ps if R[p]['sizes']]
    H.append((w, ''.join(sorted(ops)), len(ps), min(sz) if sz else 99, sorted(ps)))
H.sort(key=lambda h: (-h[2], h[3]))
with open('holes.tsv', 'w') as f:
    for w, o, n, s, ps in H: f.write(f'{w}\t{o}\t{n}\t{s}\t{",".join(ps)}\n')
print('holes (legal one-step neighbours not known):', len(H), '; by number of parents', sorted(collections.Counter(min(h[2], 6) for h in H).items()))
print('holes by operation:', collections.Counter(o for h in H for o in h[1]))

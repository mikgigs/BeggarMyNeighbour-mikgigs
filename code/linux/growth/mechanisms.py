"""Mechanisms: join two patterns of a pack when one cycle passes through positions showing both (union-find over one
representative cycle per skeleton). Output: per pack, patterns -> mechanisms; full list for the full pack."""
import glob, collections, sys
sys.path.insert(0, 'perm'); from skel import decompose
C = 'census/call/'
out = open(sys.argv[1], 'w')
for pack in sorted({f.split('skel_')[1].split('_n')[0] for f in glob.glob(C + 'skel_*')}):
    par = {}
    def find(x):
        while par.setdefault(x, x) != x: par[x] = par[par[x]]; x = par[x]
        return x
    pats = set(); deal = set(); ps = collections.defaultdict(set)
    for f in glob.glob(C + f'skel_{pack}_n*.tsv'):
        n = int(f.rsplit('_n', 1)[1][:-4]); sk = dict(l.rstrip('\n').split('\t') for l in open(f)); rep = {}
        for l in open(C + f'{pack}_n{n}.tsv'):
            x = l.rstrip('\n').split('\t'); rep.setdefault(x[-1], x[0])
            if x[1] == 'yes': deal.add(sk[x[-1]].replace('-', ''))
        for sid, s in sk.items():
            p = s.replace('-', ''); pats.add(p); find(p); ps[p].add(n)
            if sid not in rep: continue
            a0, b0 = rep[sid].split('/'); D = decompose({'P': a0, 'Q': b0, 'lead': 0}); fs = set(D['free']); rk = D['rank']
            seen = set()
            for a, b, l in D['seqs']:
                A = ''.join('*' if x in fs else rk[x] for x in a).replace('-', ''); B = ''.join('*' if x in fs else rk[x] for x in b).replace('-', '')
                seen.add(A + '/' + B if l == 0 else B + '/' + A)
            for q in seen & pats | {p}: par[find(q)] = find(p)
    # second pass: patterns seen later may now be in pats; repeat joining is cheap only via stored seen -> skip, report
    cls = collections.defaultdict(list)
    for p in pats: cls[find(p)].append(p)
    nd = sum(1 for c in cls.values() if any(p in deal for p in c))
    print(f'{pack:18s} patterns {len(pats):3d}  mechanisms {len(cls):3d}  (with equal deals: {nd})', flush=True)
    for c in sorted(cls.values(), key=lambda c: (-len(c), c)):
        out.write(f'{pack}\t{len(c)}\t{"deal" if any(p in deal for p in c) else "-"}\t' + ' '.join(sorted(c)) + '\n')

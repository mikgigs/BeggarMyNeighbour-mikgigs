"""Data tables for paper 2 (zenodo/paper2/table_courts.tex, table_ranks.tex), from results/decks/*.txt.gz (equal deals
per pack), docs/known_counts.md (completeness, longest finite game) and results/reduced_packs/results_subsets.tsv
(complete searches over subsets of court ranks). Usage: paper2_tables.py"""
import gzip, glob, re, csv, collections, os
R = './'; O = R + 'zenodo/paper2/'
known = {}
for l in open(R + 'docs/known_counts.md'):
    x = [s.strip() for s in l.split('|')[1:-1]]
    if len(x) == 5 and x[0].isdigit(): known[(int(x[0]), int(x[1]))] = (x[3], x[4])
cnt = {}
for f in glob.glob(R + 'results/decks/c*_n*.txt.gz'):
    c, n = map(int, re.search(r'c(\d)_n(\d+)', f).groups())
    if n > 52: continue
    cnt[(c, n)] = sum(1 for l in gzip.open(f, 'rt') if l[0] != '#' and len(l.split()[3].split('/')[0]) == len(l.split()[3].split('/')[1]))
# c = 4 (full pack): the same counts as Table full of the paper - results/infinite_counts.tsv (rank-blind layouts
# counted with all their deals, not only those listed) + the deals of the cycles with smallest hand >= 3 at 36-42
for r in csv.DictReader(open(R + 'results/infinite_counts.tsv'), delimiter='\t'):
    if r['courts'] == '4': cnt[(4, int(r['size']))] = int(r['infinite_deals'])
for f in glob.glob(R + 'results/census20_20261208/m0ge3_*_deals.txt.gz'):
    n = int(re.search(r'm0ge3_(\d+)_', f).group(1))
    cnt[(4, n)] += sum(1 for l in gzip.open(f, 'rt') if l[0] != '#')
# + the deals of the second J0 family (census 34 without learned cuts, 2026-12-25): 282 at 34, 294 at 36
for n in (34, 36):
    cnt[(4, n)] += sum(1 for l in open(R + f'results/new_frame_20261225/deals_{n}.txt') if l[0] != '#' and '/' in l)
with open(O + 'table_courts.tex', 'w') as o:
    for c in (1, 2, 3, 4):
        cells = []
        for n in sorted(k[1] for k in cnt if k[0] == c):
            st, lg = known.get((c, n), ('at least', '--'))
            mark = '' if st == 'complete' else ('$^*$' if st == 'complete*' else '$^+$')
            cells.append(f'{n}: {cnt[(c, n)]:,}{mark}')
        o.write(f'{c} & ' + '; '.join(cells) + r' \\' + '\n')
rows = list(csv.DictReader(open(R + 'results/reduced_packs/results_subsets.tsv'), delimiter='\t'))
g = collections.defaultdict(list)
for r in rows: g[(int(r['c']), r['ranks'])].append(r)
# exact GPU brute-force searches of three-rank packs (GPU, 2026-12-23): add sizes, check overlaps
for r in csv.DictReader(open(R + 'results/brute_exact_20261223/exact_counts.tsv'), delimiter='\t'):
    cs = r['courts']
    if not cs.isalpha(): continue          # JQKA3 = full pack, in table_courts via known_counts.md
    c = cs.count(cs[0]); rk = ''.join(x for x in 'JQKA' if x in cs); n = r['size']
    old = [q for q in g[(c, rk)] if q['n'] == n]
    if old:
        assert int(old[0]['infinite']) == int(r['infinite_exact']), (c, rk, n); continue
    g[(c, rk)].append({'n': n, 'infinite': r['infinite_exact'], 'longest_finite': r['longest_finite_cards']})
def runs(ns):
    out = []; 
    for n in ns:
        if out and n - out[-1][1] <= 2: out[-1][1] = n
        else: out.append([n, n])
    return ', '.join(f'{a}--{b}' if a != b else f'{a}' for a, b in out)
with open(O + 'table_ranks.tex', 'w') as o:
    for k in sorted(g, key=lambda k: (k[0], len(k[1]), k[1])):
        Rr = sorted(g[k], key=lambda r: int(r['n'])); inf = [(int(r['n']), int(r['infinite'])) for r in Rr if int(r['infinite']) > 0]
        sizes = ', '.join(str(n) for n, _ in inf) if inf else 'none'
        o.write(f"{k[0]} & {k[1]} & {runs([int(r['n']) for r in Rr])} & {sizes} & {sum(i for _, i in inf):,} & {int(Rr[-1]['longest_finite']):,} ({Rr[-1]['n']}) " + r'\\' + '\n')
print('written', O + 'table_courts.tex', O + 'table_ranks.tex')
# figure: infinite equal deals by size, c = 1..4 (solid = complete, hatched = lower bound)
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
fig, ax = plt.subplots(4, 1, figsize=(8, 8), sharex=True)
for i, c in enumerate((1, 2, 3, 4)):
    ns = sorted(k[1] for k in cnt if k[0] == c)
    for n in ns:
        st = known.get((c, n), ('at least', ''))[0]
        ax[i].bar(n, cnt[(c, n)], width=1.6, color='#4C72B0' if st.startswith('complete') else 'white',
                  edgecolor='#4C72B0', hatch=None if st.startswith('complete') else '///')
    ax[i].set_yscale('log'); ax[i].set_ylabel(f'c = {c}'); ax[i].set_xlim(10, 54)
ax[-1].set_xlabel('cards in pack'); ax[-1].set_xticks(range(12, 54, 2))
fig.suptitle('Infinite equal deals by pack size (solid: complete count, hatched: lower bound)', fontsize=10)
fig.tight_layout(); fig.savefig(O + 'fig_infinite_by_size.pdf'); print('written', O + 'fig_infinite_by_size.pdf')

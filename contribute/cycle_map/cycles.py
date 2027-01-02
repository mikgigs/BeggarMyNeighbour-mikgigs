"""Draws where the infinite cycles are: one map for each deck of 24 to 52 cards, and one overview of all decks. Needs numpy and matplotlib.
Solved decks: results/cycle_map/cycles/<deck>.tsv (row as on the other maps, smallest hand, cycles; counted from the cycle bank, every cycle at its start).
Open decks: the known cycles of the list of promising pieces (priority/).
Lengths: results/cycle_map/cycles/lengths.tsv (cards, tricks in one round of the cycle, cycles; column "tricks" of the cycle bank).
Usage: python contribute/cycle_map/cycles.py"""
import numpy as np
from paint import cells, plt, LinearSegmentedColormap, ROWS, INK, MUTED, OPEN
from matplotlib.colors import LogNorm
from state import *
SOLVED = list(range(24, 35, 2))
OUTD = os.path.join(RES, 'cycles'); CM = LinearSegmentedColormap.from_list('c', ['#b7d3f6', '#5598e7', '#1c5cab', '#0d366b'])

def name(r): return 'short hand first' if r >= 32 else ''.join('C' if r >> (4 - i) & 1 else '-' for i in range(5))

def load(n):
    """[(row, smallest hand, cycles)], pieces with cycles, all pieces"""
    if n in SOLVED:
        L = open(os.path.join(OUTD, '%d.tsv' % n)).read().split('\n'); w = L[0].split(); return [tuple(map(int, l.split('\t'))) for l in L[2:] if l], int(w[5]), int(w[3])
    F, hit, at = {}, 0, {c: cells(n, c) for c in CLASSES}
    for c, q, _, k in priority(n):
        if k: key = (int(at[c][0][q]), int(at[c][1][q]) + 2); F[key] = F.get(key, 0) + k; hit += 1
    return [(r, m, v) for (r, m), v in sorted(F.items())], hit, sum(count(n, c) for c in CLASSES)

def overview(D):
    """all decks: the places with cycles (rows) against the decks (columns)"""
    P = sorted({(r, m) for F, _, _ in D.values() for r, m, _ in F}); N = sorted(D); num = np.zeros((len(P), len(N)))
    for j, n in enumerate(N):
        for r, m, v in D[n][0]: num[P.index((r, m)), j] = v
    fig, ax = plt.subplots(figsize=(12, .3 * len(P) + 1.8), layout='constrained'); ax.set_xlim(-.5, len(N) - .5); ax.set_ylim(len(P) - .5, -.5)
    ax.axvspan(-.5, len(SOLVED) - .5, color=OPEN, lw=0, zorder=-1); ax.imshow(np.ma.masked_equal(num, 0), cmap=CM, norm=LogNorm(1, 1e6), aspect='auto', interpolation='nearest')
    for i in range(len(P)):
        for j in range(len(N)):
            if num[i, j]: ax.text(j, i, format(int(num[i, j]), ','), ha='center', va='center_baseline', fontsize=7.5, color='white' if num[i, j] >= 100 else INK)
    for j in range(len(N)): ax.axvline(j + .5, color='white', lw=2)
    for i in range(1, len(P)): ax.axhline(i - .5, color='#a9a7a0' if P[i][0] != P[i - 1][0] else 'white', lw=1)
    ax.set_yticks(range(len(P)), ['%s  %2d' % (name(r), m) for r, m in P], fontsize=8, family='monospace')
    ax.set_xticks(range(len(N)), ['%d\n%s\n%s' % (n, 'solved' if n in SOLVED else 'open', format(sum(v for _, _, v in D[n][0]), ',')) for n in N], fontsize=8); ax.xaxis.tick_top(); ax.tick_params(length=0, colors=MUTED); [x.set_visible(False) for x in ax.spines.values()]
    ax.set_ylabel('first five cards of the longer hand (C = court), smallest hand', fontsize=8, color=MUTED)
    ax.set_title('Where the infinite cycles start: pack size, state and number of known cycles', loc='left', fontsize=12, color=INK, pad=10)
    ax.set_xlabel('Empty on grey: searched completely, no cycle exists. Empty on white: none known yet.', fontsize=8, color=MUTED); fig.savefig(os.path.join(OUTD, 'all_decks.png'), dpi=120); plt.close(fig)

def lengths(least=1000):
    """all decks: the length of the cycles (rows) against the decks (columns); lengths with fewer cycles than least are put together"""
    T = [tuple(map(int, l.split('\t'))) for l in open(os.path.join(OUTD, 'lengths.tsv')).read().split('\n')[1:] if l]; N = sorted({n for n, _, _ in T}); A = {}
    for _, t, v in T: A[t] = A.get(t, 0) + v
    P = sorted(t for t in A if A[t] >= least); rest = len(A) - len(P); num = np.zeros((len(P) + 1, len(N)))
    for n, t, v in T: num[P.index(t) if t in P else len(P), N.index(n)] += v
    fig, ax = plt.subplots(figsize=(12, .27 * len(num) + 1.6), layout='constrained'); ax.set_xlim(-.5, len(N) - .5); ax.set_ylim(len(num) - .5, -.5)
    ax.imshow(np.ma.masked_equal(num, 0), cmap=CM, norm=LogNorm(1, 1e6), aspect='auto', interpolation='nearest')
    for i, j in zip(*np.nonzero(num)): ax.text(j, i, format(int(num[i, j]), ','), ha='center', va='center_baseline', fontsize=7.5, color='white' if num[i, j] >= 100 else INK)
    for j in range(len(N)): ax.axvline(j + .5, color='white', lw=2)
    for i in range(1, len(num)): ax.axhline(i - .5, color='#e4e2da', lw=1)
    ax.set_yticks(range(len(num)), [format(t, ',') for t in P] + ['%d other lengths' % rest], fontsize=8)
    ax.set_xticks(range(len(N)), ['%d\n%s' % (n, format(sum(v for m, _, v in T if m == n), ',')) for n in N], fontsize=8); ax.xaxis.tick_top(); ax.tick_params(length=0, colors=MUTED); [x.set_visible(False) for x in ax.spines.values()]
    ax.set_ylabel('tricks in one round of the cycle', fontsize=8, color=MUTED); ax.set_title('How long the infinite cycles are: pack size and number of known cycles', loc='left', fontsize=12, color=INK, pad=10)
    fig.savefig(os.path.join(OUTD, 'lengths.png'), dpi=120); plt.close(fig); return {n: sum(v for m, _, v in T if m == n) for n in N}

def draw_map(n, F, hit, pieces):
    W = n // 2 - 1
    there = np.zeros((ROWS, W)); num = np.zeros((ROWS, W))
    for c in CLASSES:
        if table(n, c)[1]: r, k = cells(n, c); there[r, k] = 1
    for r, m, v in F: num[r, m - 2] = v
    fig, ax = plt.subplots(figsize=(9, 5.4), layout='constrained'); ext = (1.5, n // 2 + .5, ROWS - .5, -.5); norm = LogNorm(1, 1e6)
    ax.imshow(np.ma.masked_equal(there, 0), cmap=LinearSegmentedColormap.from_list('o', [OPEN, OPEN]), aspect='auto', interpolation='nearest', extent=ext)
    im = ax.imshow(np.ma.masked_equal(num, 0), cmap=CM, norm=norm, aspect='auto', interpolation='nearest', extent=ext)
    for r, m, v in F: ax.text(m, r, format(v, ','), ha='center', va='center_baseline', fontsize=6 if v > 99999 and n > 38 else 7, color='white' if v >= 100 else INK)
    ax.axhline(31.5, color='white', lw=2); rows = sorted({r for r, _, _ in F} | {0, 16, 31}); rows = [r for r in rows if r in {x for x, _, _ in F} or all(abs(r - x) > 1 for x, _, _ in F)]
    ax.set_xticks(range(2, n // 2 + 1)); ax.set_yticks(rows + [32.5], [name(r) for r in rows] + ['short'], fontsize=7, family='monospace'); ax.tick_params(length=0, labelsize=7, colors=MUTED); [s.set_visible(False) for s in ax.spines.values()]
    ax.set_xlabel('smallest hand of the cycle (cards)', fontsize=8, color=MUTED); ax.set_ylabel('first five cards of the longer hand (C = court)', fontsize=8, color=MUTED)
    cyc = sum(v for _, _, v in F); ax.set_title('%d cards, %s cycles' % (n, ('solved: %s' if n in SOLVED else 'open: %s known') % format(cyc, ',')) + (', in %d of %s pieces' % (hit, format(pieces, ',')) if pieces else ''), loc='left', fontsize=12, color=INK)
    cb = fig.colorbar(im, ax=ax, shrink=.6, ticks=[1, 10, 100, 1000, 10000, 100000, 1000000], format=lambda v, _: format(int(v), ',')); cb.ax.minorticks_off(); cb.outline.set_visible(False); cb.ax.tick_params(length=0, labelsize=7, colors=MUTED); cb.set_label('cycles in the field (grey: %s)' % ('searched, none exists' if n in SOLVED else 'none known yet'), fontsize=8, color=MUTED)
    fig.savefig(os.path.join(OUTD, 'map_%d.png' % n), dpi=110); plt.close(fig); print(n, cyc, hit, pieces)

def main():
    L = lengths()
    D = {n: load(n) for n in SOLVED + DECKS}; overview(D); print('decks whose two totals differ:', {n: (L[n], sum(v for _, _, v in D[n][0])) for n in D if L[n] != sum(v for _, _, v in D[n][0])})
    for n, d in D.items(): draw_map(n, *d)
if __name__ == '__main__': main()

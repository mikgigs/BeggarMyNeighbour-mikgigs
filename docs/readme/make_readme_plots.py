"""Plots for the repository front page (README.md). Deals and cycles: all known, 2026-12-30. Hierarchy: the census of paper 2.
Usage: python3 docs/readme/make_readme_plots.py  -> docs/readme/*.png"""
import os, matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter
from matplotlib.patches import Patch
O = os.path.dirname(os.path.abspath(__file__))
BLUE, GREEN, ORANGE, TXT, TXT2, GRID = '#257de0', '#2e9e4f', '#f47230', '#191919', '#666666', '#e6e6e6'
SOLVED = 34  # largest pack size that is completely searched: all its cycles are known, its bars are green
plt.rcParams.update({'font.size': 11, 'axes.edgecolor': TXT2, 'axes.labelcolor': TXT, 'xtick.color': TXT2,
                     'ytick.color': TXT2, 'axes.spines.top': False, 'axes.spines.right': False, 'font.family': 'DejaVu Sans'})
def fmt(v):
    return f'{v/1e6:.1f} M' if v >= 1e6 else (f'{v/1e3:.0f} k' if v >= 1e4 else f'{v:,.0f}')
sizes = list(range(24, 53, 2))
deals = [700, 4690, 139510, 1781500, 3049970, 8769184, 118969092, 74123, 26695, 120955, 8848, 2028, 1464, 2385, 9055]  # results/infinite_counts.tsv
cycles = [10, 20, 6304, 183336, 627272, 603849, 417833, 696912, 625296, 212494, 32894, 15991, 214895, 677623, 625749]  # all known full-pack cycles: the three cycle banks

def bars(vals, title, ylabel, fname, hi):
    fig, ax = plt.subplots(figsize=(9, 4.5), dpi=150)
    ax.bar(sizes, vals, width=1.5, color=[GREEN if n <= SOLVED else BLUE for n in sizes], edgecolor='white', linewidth=2, zorder=3)
    ax.set_yscale('log'); ax.grid(axis='y', color=GRID, zorder=0); ax.set_xticks(sizes)
    ax.yaxis.set_major_formatter(FuncFormatter(lambda v, _: fmt(v)))
    ax.set_xlabel('cards in the pack (four Jacks, Queens, Kings and Aces; the rest blank)'); ax.set_ylabel(ylabel)
    ax.set_title(title, loc='left', color=TXT, fontsize=13, pad=36)
    ax.legend(handles=[Patch(color=GREEN, label='solved: all cycles known'), Patch(color=BLUE, label='open: still being searched')],
              loc='lower left', bbox_to_anchor=(-0.01, 1.03), borderaxespad=0, ncol=2, frameon=False, fontsize=10, labelcolor=TXT)
    for n in hi:
        v = vals[sizes.index(n)]
        ax.annotate(f'{v:,}', (n, v), xytext=(0, 5), textcoords='offset points', ha='center', color=TXT, fontsize=9.5)
    fig.tight_layout(); fig.savefig(os.path.join(O, fname)); plt.close(fig)

bars(deals, 'Infinite deals with equal hands, by pack size', 'infinite deals (log scale)', 'deals_by_size.png', [24, 36, 52])
bars(cycles, 'Known cycles of the full pack, by pack size', 'cycles (log scale)', 'cycles_by_size.png', [24, 38, 52])

# the hierarchy: how much each level compresses the one below (full pack, 24-52 cards)
lv = [('infinite deals', 132957058), ('cycles', 4940341), ('skeletons', 9165), ('patterns', 179), ('frames', 32)]
fig, ax = plt.subplots(figsize=(9, 3.4), dpi=150)
y = list(range(len(lv)))[::-1]
ax.barh(y, [v for _, v in lv], height=0.62, color=BLUE, edgecolor='white', linewidth=2, zorder=3)
ax.set_xscale('log'); ax.set_yticks(y); ax.set_yticklabels([n for n, _ in lv], color=TXT)
ax.grid(axis='x', color=GRID, zorder=0); ax.xaxis.set_major_formatter(FuncFormatter(lambda v, _: fmt(v)))
for yy, (_, v) in zip(y, lv):
    ax.text(v * 1.25, yy, f'{v:,}', va='center', color=TXT, fontsize=10)
ax.set_xlim(10, 132957058 * 30)
ax.set_title('From deals to a grammar: the full pack, 24 to 52 cards', loc='left', color=TXT, fontsize=13, pad=12)
fig.tight_layout(); fig.savefig(os.path.join(O, 'hierarchy.png')); plt.close(fig)

# the top 100,000 longest finite games of the standard pack: histogram of their lengths (bins of 50 cards, log count)
top = os.path.join(O, '..', '..', 'results', 'longest_games', 'top100k_turns_tricks_deck.txt')
L = sorted((int(l.split()[0]) for l in open(top) if l.strip()), reverse=True)
fig, ax = plt.subplots(figsize=(9, 4.2), dpi=150)
lo = L[-1] // 50 * 50
ax.hist(L, bins=range(lo, L[0] + 100, 50), color=BLUE, edgecolor='white', linewidth=1, zorder=3)
ax.set_yscale('log'); ax.grid(axis='y', color=GRID, zorder=0)
ax.xaxis.set_major_formatter(FuncFormatter(lambda v, _: f'{v:,.0f}'))
ax.yaxis.set_major_formatter(FuncFormatter(lambda v, _: f'{v:,.0f}'))
ax.set_xlabel('cards played in the game (bins of 50 cards)'); ax.set_ylabel('games (log scale)')
ax.annotate(f'lowest entry: {L[-1]:,}', (L[-1], 1), xytext=(L[-1] + 150, 20000), color=TXT, fontsize=9.5)
ax.annotate(f'record: {L[0]:,} cards', (L[0] + 25, 1.1), xytext=(L[0] - 1300, 6), color=TXT, fontsize=9.5,
            arrowprops=dict(arrowstyle='->', color=TXT2, lw=1))
ax.set_ylim(0.8, None)
ax.set_title(f'The {len(L):,} longest finite games we know, standard pack', loc='left', color=TXT, fontsize=13, pad=12)
fig.tight_layout(); fig.savefig(os.path.join(O, 'longest_games.png')); plt.close(fig)
print('written', O)

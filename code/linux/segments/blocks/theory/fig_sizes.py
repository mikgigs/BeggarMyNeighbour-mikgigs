#!/usr/bin/env python3
"""Figure of paper 3: known cycles by number of cards, full pack and all other packs, from results/ALL_PACKS.txt.
Usage: python3 fig_sizes.py OUT.pdf"""
import collections, os, sys
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

here = os.path.dirname(os.path.abspath(__file__))
f = os.path.join(here, '../../../../../results/ALL_PACKS.txt')
full, rest = collections.Counter(), collections.Counter()
for line in open(f):
    w = line.rstrip('\n').split('\t')
    if line.startswith('#') or w[0] == 'courts':
        continue
    is_full = sorted(w[0].split()) == ['4A', '4J', '4K', '4Q']
    (full if is_full else rest)[int(w[1])] += int(w[2])
print('full pack', sum(full.values()), 'up to 52:', sum(v for k, v in full.items() if k <= 52), 'other packs', sum(rest.values()))

plt.rcParams.update({'font.family': 'serif', 'font.size': 8, 'pdf.fonttype': 42})
fig, ax = plt.subplots(figsize=(5.7, 2.5))
ink, muted = '#222222', '#666666'
for c, colour, mark, name in ((rest, '#eb6834', 's', 'all other packs'), (full, '#2a78d6', 'o', 'full pack')):
    lo, hi = min(c), max(c)
    xs = range(lo, hi + 1)
    ax.plot(xs, [c.get(x) or float('nan') for x in xs], color=colour, marker=mark, ms=2.8, lw=1.3, label=name)
ax.set_yscale('log')
ax.axvline(52, color=muted, lw=.7, ls=(0, (2, 2)))
ax.text(52.6, 1.1, '52 cards', color=muted, fontsize=7.5)
ax.set_xlabel('cards in the pack', color=ink)
ax.set_ylabel('known cycles', color=ink)
ax.set_xlim(5, 79)
ax.grid(axis='y', color='#e4e4e4', lw=.6)
ax.set_axisbelow(True)
for s in ('top', 'right'):
    ax.spines[s].set_visible(False)
ax.tick_params(which='both', colors=muted, width=.6)
ax.minorticks_off()
ax.legend(frameon=False, loc='upper left', fontsize=8)
fig.tight_layout(pad=.4)
fig.savefig(sys.argv[1])

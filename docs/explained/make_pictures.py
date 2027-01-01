"""Draws the pictures of grammar.md and rings.md. The card rows are played by play.py, not drawn by hand.
Usage: python docs/explained/make_pictures.py   (needs matplotlib)"""
import os, matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Circle, FancyArrowPatch
from play import loop
O = os.path.dirname(os.path.abspath(__file__))
TXT, TXT2, A, B, C, GREY = '#191919', '#666666', '#cfe1f8', '#fbdccb', '#c9efe6', '#eeeeee'
plt.rcParams.update({'font.family': 'DejaVu Sans', 'font.size': 11})

def card(ax, x, y, c, col, w=.86, h=.9):
    ax.add_patch(FancyBboxPatch((x + .07, y - h / 2), w, h, boxstyle='round,pad=0,rounding_size=.15', fc=col, ec='#8a8a8a', lw=.8))
    if c != '-': ax.text(x + .5, y, c, ha='center', va='center', fontsize=11, color=TXT, fontweight='bold', family='DejaVu Sans Mono')

def save(fig, name): fig.savefig(os.path.join(O, name), dpi=130, bbox_inches='tight', facecolor='white'); plt.close(fig)

# 1. the tape: one full round of three pieces, played
blocks = ['--J', '--A-K-J', '--K---J']; out, s = loop(''.join(blocks) + '-/J-'); rows = [h for h, l in out if h[1] == 'J-' and l == 0] + [out[0][0]]
fig, ax = plt.subplots(figsize=(11, 5.4)); order = [(3, A, '1'), (7, B, '2'), (7, C, '3')]
for r, h in enumerate(rows):
    y = -1.45 * r; x = 0; seq = [order[(r + i) % 3] for i in range(3)]
    for n, col, name in seq:
        for c in h[0][x:x + n]: card(ax, x, y, c, col); x += 1
    card(ax, x, y, h[0][x], 'white'); assert x + 1 == len(h[0])
    for i, c in enumerate(h[1]): card(ax, 21 + i, y, c, 'white')
    ax.text(-.5, y, 'start' if r == 0 else 'after %d' % r if r < len(rows) - 1 else 'after %d = start' % r, ha='right', va='center', color=TXT2)
ax.text(0, 1.05, 'the long hand = the tape (read from the left, written at the right)', color=TXT, fontsize=11.5); ax.text(21, 1.05, 'the short hand', color=TXT, fontsize=11.5)
ax.set_xlim(-5, 25); ax.set_ylim(-1.45 * len(rows) + .6, 1.8); ax.axis('off'); save(fig, 'tape.png')

# 2. the five levels, on the loop of Casella et al.
L = [('Frame', '*QJ [ 1 ] [ 2 ] QKQK / K*J', 'a sentence with two gaps'),
     ('Pattern', '*QJ AKAAJ J QKQK / K*J', 'the gaps are filled: AKAAJ and J'),
     ('Skeleton', '*QJ--------A-KAAJ--J--Q----K---------Q----K---/-K*-J-', 'blank cards are put between the courts'),
     ('Loop', 'AQJ--------A-KAAJ--J--Q----K---------Q----K---/-KQ-J-', 'the wildcards * get a rank: an Ace and a Queen'),
     ('Deals', '30 deals with 26 cards each', 'every deal whose game runs into the loop')]
fig, ax = plt.subplots(figsize=(11, 5.6))
for i, (n, t, why) in enumerate(L):
    y = -i * 1.25; ax.add_patch(FancyBboxPatch((0, y - .4), 10, .8, boxstyle='round,pad=0,rounding_size=.12', fc=[A, A, C, C, B][i], ec='none'))
    ax.text(.2, y, n, va='center', fontsize=13, fontweight='bold', color=TXT); ax.text(2, y + .13, t, va='center', fontsize=10.5, family='DejaVu Sans Mono', color=TXT); ax.text(2, y - .2, why, va='center', fontsize=9.5, color=TXT2)
    if i: ax.add_patch(FancyArrowPatch((1, y + .84), (1, y + .42), arrowstyle='-|>', mutation_scale=14, color=TXT2))
ax.set_xlim(-.1, 10.1); ax.set_ylim(-5.5, .5); ax.axis('off'); save(fig, 'levels.png')

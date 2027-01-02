"""Draws the map of every deck and writes results/cycle_map/README.md from the returned results. Needs numpy and matplotlib.
Usage: python contribute/cycle_map/paint.py [deck ...]"""
import re, sys
import numpy as np, matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap
from state import *
ROWS = 34                                    # 32 patterns of the first five cards of the longer hand; 2 rows when the shorter hand moves
INK, MUTED, OPEN, CYC, PRI = '#0b0b0b', '#52514e', '#e9e8e4', '#d03b3b', '#eda100'
CMAP = LinearSegmentedColormap.from_list('b', [OPEN, '#b7d3f6', '#5598e7', '#1c5cab', '#0d366b'])

def cells(n, cls):
    """for every piece its row and column on the map"""
    t, N = table(n, cls); row = np.empty(N, np.int8); col = np.empty(N, np.int16)
    for (x, y, a), (b, k, c1, h0, h1) in t.items():
        f = np.arange(1 << k if a > 0 else 1).repeat(c1); g = np.minimum(f, 1) + 32 if h0 <= h1 else sum((f >> i & 1) << (4 - i) for i in range(5))
        row[b:b + len(f)] = g; col[b:b + len(f)] = min(h0, h1) - 2
    return row, col

def draw(ax, frac, marks, n):
    im = ax.imshow(np.ma.masked_invalid(frac), cmap=CMAP, vmin=0, vmax=1, aspect='auto', interpolation='nearest', extent=(1.5, n // 2 + .5, ROWS - .5, -.5))
    for (r, c), k in marks.items():
        if k: ax.plot(c + 2, r, 'o', ms=5.5, mfc=CYC, mec='white', mew=.8)
        else: ax.plot(c + 2, r, 's', ms=5, mfc='none', mec=PRI, mew=1.2)
    ax.axhline(31.5, color='white', lw=2); ax.set_xticks([2, 5, 10, 15, 18] + [v for v in (22, 26) if v <= n // 2]); ax.set_yticks([0, 16, 31, 32.5], ['-----', 'C----', 'CCCCC', 'short'], fontsize=7)
    ax.tick_params(length=0, labelsize=7, colors=MUTED); [s.set_visible(False) for s in ax.spines.values()]; return im

def proved_bar(n, x):
    """bar of the share of pieces searched without cuts, for the page of the maps"""
    from front import bar, BLUE, GREEN
    return bar('proved_%d' % n, x, GREEN if x >= 1 else BLUE).replace('docs/', '../../docs/', 1) + '&nbsp;' + ('100%' if x >= 1 else '%.1f%%' % min(99.9, 100 * x))

def main():
    decks = [int(x) for x in sys.argv[1:]] or DECKS; os.makedirs(RES, exist_ok=True); lines, over = [], []; good = [0, 0]; front = {}; sb = [0, 0]; uns = []
    for n in decks:
        st = State(n); W = n // 2 - 1; tot = np.zeros((ROWS, W)); pr = tot.copy(); an = tot.copy(); marks = {}; cc = []
        for c in CLASSES:
            row, col = cells(n, c); p = np.frombuffer(st.proved[c], np.uint8); u = p | np.frombuffer(st.cuts[c], np.uint8)
            for a, w in ((tot, None), (pr, p), (an, u)): np.add.at(a, (row, col), 1 if w is None else w)
            cc.append((len(p), int(p.sum()), int(u.sum())))
            for cl, q, why, k in priority(n):
                if cl == c: key = (int(row[q]), int(col[q])); marks[key] = marks.get(key, 0) + k
        with np.errstate(invalid='ignore', divide='ignore'): fp, fa = pr / tot, an / tot
        P = sum(x[1] for x in cc); U = sum(x[2] for x in cc); N = sum(x[0] for x in cc); pri = priority(n); done = sum(st.proved[c][q] for c, q, _, _ in pri); heavy = {k for k, v in st.tried.items() if v >= 10 ** 6} | {k for k, v in sizes(n).items() if v > 5e9}; heavy = sum(not st.proved[c][q] for c, q in heavy)
        pct = lambda a, b: ('%.4f%%' if 0 < a < b / 1000 else '%.2f%%') % (100 * a / b)
        fig, ax = plt.subplots(1, 2, figsize=(11, 5), sharey=True, layout='constrained'); fig.patch.set_facecolor('white')
        draw(ax[0], fp, marks, n); im = draw(ax[1], fa, marks, n)
        ax[0].set_title('Proved: finished without cuts, %s' % pct(P, N), loc='left', fontsize=10, color=INK); ax[1].set_title('Finished with or without cuts, %s' % pct(U, N), loc='left', fontsize=10, color=INK)
        for x in ax: x.set_xlabel('smallest hand of the cycle (cards)', fontsize=8, color=MUTED)
        ax[0].set_ylabel('first five cards of the longer hand (C = court)', fontsize=8, color=MUTED)
        cb = fig.colorbar(im, ax=ax, shrink=.6, format=lambda v, _: '%d%%' % round(100 * v)); cb.outline.set_visible(False); cb.ax.tick_params(length=0, labelsize=7, colors=MUTED); cb.set_label('pieces finished', fontsize=8, color=MUTED)
        ax[1].legend(handles=[plt.Line2D([], [], ls='', marker='o', mfc=CYC, mec='white', label='known cycles here'), plt.Line2D([], [], ls='', marker='s', mfc='none', mec=PRI, label='promising, no known cycle')], loc='upper center', bbox_to_anchor=(.5, -.1), ncols=2, fontsize=8, frameon=False)
        fig.suptitle('%d cards: %s pieces' % (n, format(N, ',')), x=.01, ha='left', fontsize=13, color=INK); fig.savefig(os.path.join(RES, 'map_%d.png' % n), dpi=110); plt.close(fig)
        sp = subpieces(n); sb[0] += sum(w in st.subs.get((c, q), {}) or st.proved[c][q] for _, c, q, w, _ in sp); sb[1] += len(sp)
        lines.append('| [%d](#%d-cards)%s | %s | %s | %s | %s | %d of %d | %s |' % (n, n, ' (on hold)' if n in ON_HOLD else '', format(N, ','), pct(P, N), pct(U, N), format(heavy, ','), done, len(pri), format(sum(r[3] for r in pri), ',')))
        front[n] = (P == N, done, len(pri), sum(r[3] for r in pri), P / N); good[0] += done; good[1] += len(pri); uns.append('| %d | %s | %s | %s known | promising pieces solved: %d of %d |' % (n, '**solved**' if P == N else 'unsolved', proved_bar(n, P / N), format(sum(r[3] for r in pri), ','), done, len(pri)))
        over.append('## %d cards\n\n![Map of the %d-card pack](map_%d.png)\n' % (n, n, n)); print(lines[-1], flush=True)
    if len(decks) == len(DECKS):
        import cycles; cycles.main()                                                                       # the maps of the cycles
        with open(os.path.join(RES, 'README.md'), 'w') as f: f.write(open(os.path.join(HERE, 'page.md')).read().replace('@SUBPIECES@', '%s of %s' % (format(sb[0], ','), format(sb[1], ','))).replace('@PROMISING@', '%s of %s' % (format(good[0], ','), format(good[1], ','))).replace('@SOLVEDLINKS@', ' · '.join('[%d](cycles/map_%d.png)' % (n, n) for n in range(24, 35, 2))).replace('@OPENLINKS@', ' · '.join('[%d](cycles/map_%d.png)' % (n, n) for n in DECKS)).replace('@UNSOLVED@', '\n'.join(uns)).replace('@TABLE@', '\n'.join(lines)).replace('@MAPS@', '\n'.join(over)))
        fn = os.path.join(ROOT, 'README.md'); s = open(fn, encoding='utf-8').read(); a, b = '<!-- map status -->', '<!-- end map status -->'      # the front page
        if a in s and b in s:
            solved = [n for n, l in zip(decks, uns) if '**solved**' in l]; open_ = [str(n) for n in decks if n not in solved]
            t = 'Full packs of every even size up to 34 cards%s are **solved**: all their infinite cycles are known. Unsolved: %s cards. Promising pieces solved so far: **%s of %s** ([map](results/cycle_map/README.md), [take part](contribute/cycle_map/README.md)).' % (''.join(', %d' % n for n in solved), ', '.join(open_), format(good[0], ','), format(good[1], ','))
            old = {n: sum(int(l.split('\t')[2]) for l in open(os.path.join(RES, 'cycles', '%d.tsv' % n)).read().split('\n')[2:] if l) for n in cycles.SOLVED}; al = cycles.SOLVED + decks; ok = [n for n in al if n in old or front[n][0]]
            from front import deck_table
            t = t.replace('Promising pieces solved so far', 'Most promising places searched so far') + '\n\n' + deck_table(al, ok, {n: front[n][1:3] for n in decks}, {n: old[n] if n in old else front[n][3] for n in al}, {n: front[n][4] for n in decks})
            s = re.sub(r'badge/pack%20sizes%20solved-[^)]*-brightgreen', lambda m: 'badge/pack%%20sizes%%20solved-%d%%20of%%20%d%%20%%28%.0f%%25%%29-brightgreen' % (len(ok), len(al), 100 * len(ok) / len(al)), s)
            open(fn, 'w', encoding='utf-8', newline='\n').write(s[:s.index(a) + len(a)] + '\n' + t + '\n' + s[s.index(b):])
if __name__ == '__main__': main()

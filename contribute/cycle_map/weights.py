"""Heat maps of the weight: how many positions the search without cuts needs, from random pieces in every field of the map.
Usage: python contribute/cycle_map/weights.py sample DECK [pieces per field]     weighs the pieces with piece_size.c -> results/cycle_map/weights/DECK.tsv
       python contribute/cycle_map/weights.py draw                               one picture per deck and one of all decks together"""
import sys, subprocess, tempfile, random
from paint import *
from matplotlib.colors import ListedColormap, BoundaryNorm
WDIR = os.path.join(RES, 'weights'); SRC = os.path.join(ROOT, 'code', 'linux', 'census_lazy', 'balanced', 'piece_size.c')
LEV = [0, 6, 7, 8, 9, np.log10(5e9), 11, 12, 13, 17]
COL = ['#f3f7fc', '#dce9f9', '#bdd6f4', '#96bdec', '#6c9fe0', '#4680cd', '#2a62ae', '#17468a', '#0a2a5c']

def sample(n, m):
    os.makedirs(WDIR, exist_ok=True); r = random.Random(n); out = {}
    with tempfile.TemporaryDirectory() as d:
        exe = os.path.join(d, 'piece_size'); subprocess.run(['gcc', '-O3', '-march=native', '-fopenmp', '-w', '-o', exe, SRC, '-lm'], check=True)
        for c, (lo, hi) in CLASSES.items():
            row, col = cells(n, c); key = row.astype(int) * 100 + col; o = np.argsort(key, kind='stable'); k, s = np.unique(key[o], return_index=True); s = list(s) + [len(o)]; ps = []
            for i in range(len(k)): b = o[s[i]:s[i + 1]]; ps += [int(b[j]) for j in r.sample(range(len(b)), min(m, len(b)))]
            f = os.path.join(d, 'p'); open(f, 'w').write('\n'.join(map(str, sorted(ps))) + '\n')
            e = dict(os.environ, RANKS='0', SPLITK=str(SPLITK), NOWEIGHT='1', M0MIN=str(lo), M0MAX=str(hi), PIECES=f, PROBES='100000000', SECS='0.002', OMP_NUM_THREADS='1')
            w = {}
            for l in subprocess.run([exe, str(n)], env=e, capture_output=True, text=True).stdout.splitlines():
                l = l.split()
                if l and l[0] == 'W': w[int(l[1])] = float(l[2])
            for q in ps: out.setdefault((int(row[q]), int(col[q])), []).append(w.get(q, 0))       # no W line: the piece ends at once
    with open(os.path.join(WDIR, '%d.tsv' % n), 'w') as f:
        f.write('row\tsmallest_hand\tpieces_weighed\tmedian_positions\tshare_below_1e8\tshare_above_5e9\n')
        for (a, b), v in sorted(out.items()): f.write('%d\t%d\t%d\t%.1e\t%.2f\t%.2f\n' % (a, b + 2, len(v), np.median(v), np.mean([x < 1e8 for x in v]), np.mean([x > 5e9 for x in v])))
    print(n, sum(map(len, out.values())), 'pieces in', len(out), 'fields')

def heat(ax, n, ms=5):
    a = np.full((ROWS, n // 2 - 1), np.nan)
    for l in list(open(os.path.join(WDIR, '%d.tsv' % n)))[1:]: w = l.split(); a[int(w[0]), int(w[1]) - 2] = np.log10(max(float(w[3]), 1))
    im = ax.imshow(np.ma.masked_invalid(a), cmap=ListedColormap(COL), norm=BoundaryNorm(LEV, len(COL)), aspect='auto', interpolation='nearest', extent=(1.5, n // 2 + .5, ROWS - .5, -.5)); marks = {}
    for c in CLASSES:
        row, col = cells(n, c)
        for cl, q, why, k in priority(n):
            if cl == c: marks[int(row[q]), int(col[q])] = marks.get((int(row[q]), int(col[q])), 0) + k
    for (r, c), k in marks.items():
        if k: ax.plot(c + 2, r, 'o', ms=ms, mfc=CYC, mec='white', mew=.8)
        else: ax.plot(c + 2, r, 's', ms=ms, mfc='none', mec=PRI, mew=1.3)
    ax.axhline(31.5, color='white', lw=2); ax.set_xticks([2, 6, 10, 14, 18] + [v for v in (22, 26) if v <= n // 2]); ax.set_yticks([0, 16, 31, 32.5], ['-----', 'C----', 'CCCCC', 'short'], fontsize=7)
    ax.tick_params(length=0, labelsize=7, colors=MUTED); [s.set_visible(False) for s in ax.spines.values()]; return im

def finish(fig, im, ax, y):
    cb = fig.colorbar(im, ax=ax, shrink=.75, ticks=LEV[1:-1], format=matplotlib.ticker.FixedFormatter(['1 million', '10 million', '100 million', '1,000 million', '5,000 million', '10¹¹', '10¹²', '10¹³']))
    cb.outline.set_visible(False); cb.ax.tick_params(length=0, labelsize=7, colors=MUTED); cb.set_label('positions of a typical piece (median)', fontsize=8, color=MUTED)
    fig.legend(handles=[plt.Line2D([], [], ls='', marker='o', mfc=CYC, mec='white', label='known cycles here'), plt.Line2D([], [], ls='', marker='s', mfc='none', mec=PRI, label='promising, no known cycle')], loc='outside lower center', ncols=2, fontsize=8, frameon=False)

def picture():
    fig, ax = plt.subplots(3, 3, figsize=(13, 11), sharey=True, layout='constrained'); fig.patch.set_facecolor('white')
    for n, x in zip(DECKS, ax.flat): im = heat(x, n, 3.8); x.set_title('%d cards' % n, loc='left', fontsize=10, color=INK)
    for x in ax[2]: x.set_xlabel('smallest hand of the cycle (cards)', fontsize=8, color=MUTED)
    ax[1, 0].set_ylabel('first five cards of the longer hand (C = court)', fontsize=8, color=MUTED); finish(fig, im, ax, 0)
    fig.suptitle('How heavy is the search without cuts? Darker = heavier', x=.01, ha='left', fontsize=13, color=INK); fig.savefig(os.path.join(WDIR, 'all_decks.png'), dpi=110); plt.close(fig)
    for n in DECKS:
        fig, x = plt.subplots(figsize=(8.5, 5.6), layout='constrained'); fig.patch.set_facecolor('white'); im = heat(x, n, 5.5); x.set_xlabel('smallest hand of the cycle (cards)', fontsize=8, color=MUTED)
        x.set_ylabel('first five cards of the longer hand (C = court)', fontsize=8, color=MUTED); finish(fig, im, x, 0); fig.suptitle('%d cards: weight of the pieces' % n, x=.01, ha='left', fontsize=12, color=INK)
        fig.savefig(os.path.join(WDIR, 'weight_%d.png' % n), dpi=110); plt.close(fig)
if __name__ == '__main__':
    if sys.argv[1] == 'sample': sample(int(sys.argv[2]), int(sys.argv[3]) if len(sys.argv) > 3 else 15)
    else: picture()

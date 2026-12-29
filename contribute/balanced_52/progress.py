"""Progress of the balanced census at 52: reads results/balanced_census_52/returned/*.txt (lines 'D piece m0 positions
cycles seconds' and 'C piece cycle'), checks them, and writes results/balanced_census_52/PROGRESS.md and cycles.txt.
Usage: python contribute/balanced_52/progress.py [--write]"""
import os, sys, glob
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from chunks import PIECES, NCHUNKS, SIZE, name, pieces
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
RES = os.path.join(ROOT, 'results', 'balanced_census_52')

def load_done():
    done = {}
    for f in sorted(glob.glob(os.path.join(RES, 'returned', '*.txt'))):
        for line in open(f):
            x = line.split()
            if len(x) >= 6 and x[0] == 'D' and x[1].isdigit():
                done[int(x[1])] = (int(x[2]), int(x[4]), float(x[5]))
    return done

def load_cycles():
    cyc = {}
    for f in sorted(glob.glob(os.path.join(RES, 'returned', '*.txt'))):
        for line in open(f):
            x = line.split()
            if len(x) == 3 and x[0] == 'C' and x[1].isdigit():
                cyc.setdefault(x[2], set()).add(int(x[1]))
    return cyc

BINS = [(600, 'under 10 min'), (3600, '10-60 min'), (36000, '1-10 h'), (float('inf'), 'over 10 h')]
BLUES = ['#84b9f3', '#338ced', '#1b64be', '#0e3d7e']
FREE, CLAIMED, INK, INK2 = '#e6e6e6', '#f47230', '#191919', '#666666'

def chunk_states(done, cyc):
    import datetime
    claims = {}
    for line in open(os.path.join(ROOT, 'contribute', 'balanced_52', 'claims.tsv')):
        f = line.rstrip('\n').split('\t')
        if f[0] != 'chunk' and len(f) >= 6:
            claims[f[0]] = f
    found = {p // SIZE for ps in cyc.values() for p in ps}
    st = []
    for k in range(NCHUNKS):
        a, b = pieces(k); n = b - a + 1
        got = [done[p] for p in range(a, b + 1) if p in done]
        secs = sum(g[2] for g in got)
        if len(got) == n:
            kind = 'done'
        elif got or name(k) in claims:
            kind = 'claimed'
        else:
            kind = 'free'
        st.append((kind, secs, k in found))
    return st

def draw_map(st, path):
    import matplotlib; matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    from matplotlib.patches import Rectangle, Patch
    from matplotlib.lines import Line2D
    W = 64; R = (NCHUNKS + W - 1) // W
    fig, ax = plt.subplots(figsize=(9, 9.6), dpi=110)
    for k, (kind, secs, hit) in enumerate(st):
        r, c = divmod(k, W)
        if kind == 'done':
            col = BLUES[next(i for i, (t, _) in enumerate(BINS) if secs < t)]; hatch = None
        elif kind == 'claimed':
            col = CLAIMED; hatch = '////'
        else:
            col = FREE; hatch = None
        ax.add_patch(Rectangle((c + 0.06, r + 0.06), 0.88, 0.88, facecolor=col, edgecolor='white' if hatch else col,
                               linewidth=0, hatch=hatch))
        if hit:
            ax.plot(c + 0.5, r + 0.5, 'o', ms=5, mfc=INK, mec='white', mew=1)
    ax.set_xlim(0, W); ax.set_ylim(R, 0); ax.set_aspect('equal')
    ax.set_xticks([0, 16, 32, 48, 63]); ax.set_xticklabels(['+0', '+16', '+32', '+48', '+63'], color=INK2, fontsize=8)
    ax.set_yticks([r + 0.5 for r in range(0, R, 8)]); ax.set_yticklabels([name(r * W) for r in range(0, R, 8)], color=INK2, fontsize=8)
    ax.tick_params(length=0)
    for sp in ax.spines.values(): sp.set_visible(False)
    nd = sum(1 for s in st if s[0] == 'done'); nc = sum(1 for s in st if s[0] == 'claimed')
    ax.set_title(f'Balanced census at 52: the {NCHUNKS:,} chunks ({nd:,} done, {nc:,} claimed or partly done)\n'
                 'one cell = 1,024 pieces; row label = first chunk of the row; volunteers from the top, the project from the bottom row',
                 color=INK, fontsize=10, loc='left')
    h = [Patch(facecolor=FREE, label='free'), Patch(facecolor=CLAIMED, hatch='////', edgecolor='white', label='claimed or partly done')]
    h += [Patch(facecolor=BLUES[i], label=f'done, {lab} (one thread)') for i, (_, lab) in enumerate(BINS)]
    h += [Line2D([], [], marker='o', ls='', mfc=INK, mec='white', ms=6, label='a cycle found')]
    ax.legend(handles=h, loc='upper center', bbox_to_anchor=(0.5, -0.03), ncol=3, frameon=False, fontsize=8, labelcolor=INK)
    fig.tight_layout(); fig.savefig(path, facecolor='white'); plt.close(fig)

if __name__ == '__main__':
    done = load_done(); cyc = load_cycles()
    nd = len(done); secs = sum(v[2] for v in done.values())
    chunks_done = sum(1 for k in range(NCHUNKS) if all(p in done for p in range(*[pieces(k)[0], pieces(k)[1] + 1])))
    bad = [c for c, ps in cyc.items() if not all(p in done for p in ps)]
    lines = ['# Balanced census of the full pack at 52 cards: progress', '',
             f'Pieces done: **{nd:,} of {PIECES:,}** ({100.0 * nd / PIECES:.4f} %); complete chunks: {chunks_done:,} of {NCHUNKS:,}.',
             f'CPU time of the pieces done: {secs / 3600:.1f} hours (one thread).', '',
             f'Cycles found: {len(cyc)} (listed in [`cycles.txt`](cycles.txt), with the pieces that found them).', '']
    if bad:
        lines.append(f'Warning: {len(bad)} cycles come from pieces without a done line.')
    print('\n'.join(lines))
    st = chunk_states(done, cyc)
    from collections import Counter
    tab = Counter()
    for kind, secs, hit in st:
        tab[kind if kind != 'done' else 'done, ' + next(lab for t, lab in BINS if secs < t)] += 1
    lines += ['![Chunk map](map.png)', '', '| chunks | count |', '|---|---:|']
    for key in ['free', 'claimed'] + ['done, ' + lab for _, lab in BINS]:
        lines.append(f'| {key} | {tab[key]:,} |')
    lines.append('')
    if '--write' in sys.argv:
        draw_map(st, os.path.join(RES, 'map.png'))
        open(os.path.join(RES, 'PROGRESS.md'), 'w').write('\n'.join(lines) + '\n')
        with open(os.path.join(RES, 'cycles.txt'), 'w') as o:
            o.write('# cycle (census start)  pieces\n')
            for c in sorted(cyc):
                o.write(c + '  ' + ','.join(map(str, sorted(cyc[c]))) + '\n')
        badge = f'{nd:,}'.replace(',', '%2C')
        rp = os.path.join(ROOT, 'README.md'); s = open(rp).read()
        import re
        s = re.sub(r'balanced%20census%2052-[0-9%C]+%20of%204%2C194%2C880', f'balanced%20census%2052-{badge}%20of%204%2C194%2C880', s)
        open(rp, 'w').write(s)

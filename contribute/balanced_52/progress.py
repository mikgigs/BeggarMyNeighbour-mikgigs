"""Progress of the balanced census at 52: reads results/balanced_census_52/returned/*.txt (lines 'D piece m0 positions
cycles seconds' and 'C piece cycle'), checks them, and writes results/balanced_census_52/PROGRESS.md and cycles.txt.
Usage: python contribute/balanced_52/progress.py [--write] [--hunt]
(--hunt: the hunt mode, results/balanced_hunt_52/, claims in hunt_claims.tsv)"""
import os, sys, glob
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from chunks import PIECES, NCHUNKS, SIZE, name, pieces, chunk_of, HUNT, MID, MID36, N, claims_file
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
RES = os.path.join(ROOT, 'results', 'mid_census_36' if MID36 else 'mid_hunt_52' if MID else 'balanced_hunt_52' if HUNT else 'balanced_census_52')
TITLE = 'Mid-hand census at 36' if MID36 else 'Mid-hand hunt at 52' if MID else 'Balanced hunt at 52' if HUNT else 'Balanced census at 52'

def load_done():
    """Pieces returned: q -> (m0, cycles, seconds, unfinished, positions), summed over the piece and all its items.
    unfinished: the piece still has open work items (S lines without an E line), or it was stopped by a budget
    without SPLIT (a D line ending in T and no S line: it must be run again with SPLIT)."""
    dl, add, opened, closed = {}, {}, set(), set()
    for f in sorted(glob.glob(os.path.join(RES, 'returned', '*.txt'))):
        for line in open(f):
            x = line.split()
            if len(x) >= 6 and x[0] == 'D' and x[1].isdigit():
                q, t = int(x[1]), (int(x[2]), int(x[3]), int(x[4]), float(x[5]), len(x) > 6 and x[6] == 'T')
                # several D lines for a piece (a rerun with a larger budget, RETRY): a finished one wins, else the deepest;
                # the seconds of all runs are added
                if q not in dl:
                    dl[q] = t
                else:
                    o = dl[q]; best = o if (not o[4] and t[4]) or (o[4] == t[4] and o[1] >= t[1]) else t
                    dl[q] = best[:3] + (o[3] + t[3],) + best[4:]
            elif len(x) >= 7 and x[0] == 'E' and x[1].isdigit():
                key = (int(x[1]), x[2])
                if key not in closed:
                    closed.add(key)
                    a = add.setdefault(key[0], [0, 0, 0.0]); a[0] += int(x[4]); a[1] += int(x[5]); a[2] += float(x[6])
            elif len(x) == 3 and x[0] == 'S' and x[1].isdigit():
                opened.add((int(x[1]), x[2]))
    has_s = {q for q, _ in opened}
    still = {q for q, _ in opened - closed}
    done = {}
    for q, (m0, pos, cyc, sec, t) in dl.items():
        a = add.get(q, [0, 0, 0.0])
        unfinished = (q in still) or (t and q not in has_s)
        done[q] = (m0, cyc + a[1], sec + a[2], unfinished, pos + a[0])
    return done

def open_items():
    """Number of work items written (S) and not yet run (no E line)."""
    opened, closed = set(), set()
    for f in sorted(glob.glob(os.path.join(RES, 'returned', '*.txt'))):
        for line in open(f):
            x = line.split()
            if len(x) == 3 and x[0] == 'S':
                opened.add((x[1], x[2]))
            elif len(x) >= 7 and x[0] == 'E':
                closed.add((x[1], x[2]))
    return len(opened - closed)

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
    for line in open(claims_file(os.path.join(ROOT, 'contribute', 'balanced_52'))):
        f = line.rstrip('\n').split('\t')
        if f[0] != 'chunk' and len(f) >= 6:
            claims[f[0]] = f
    found = {chunk_of(p) for ps in cyc.values() for p in ps}
    st = []
    for k in range(NCHUNKS):
        ps = pieces(k); n = len(ps)
        got = [done[p] for p in ps if p in done]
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
    ax.set_title(f'{TITLE}: the {NCHUNKS:,} chunks ({nd:,} done, {nc:,} claimed or partly done)\n'
                 'one cell = one chunk (every 4,097th piece); row label = first chunk of the row; volunteers from the bottom, the project from the top',
                 color=INK, fontsize=10, loc='left')
    h = [Patch(facecolor=FREE, label='free'), Patch(facecolor=CLAIMED, hatch='////', edgecolor='white', label='claimed or partly done')]
    h += [Patch(facecolor=BLUES[i], label=f'done, {lab} (one thread)') for i, (_, lab) in enumerate(BINS)]
    h += [Line2D([], [], marker='o', ls='', mfc=INK, mec='white', ms=6, label='a cycle found')]
    ax.legend(handles=h, loc='upper center', bbox_to_anchor=(0.5, -0.03), ncol=3, frameon=False, fontsize=8, labelcolor=INK)
    fig.tight_layout(); fig.savefig(path, facecolor='white'); plt.close(fig)

PBINS = [(1, 'under 1 s'), (10, '1-10 s'), (100, '10-100 s'), (float('inf'), 'over 100 s')]

def draw_costmap(done, path):
    """mean one-thread seconds per piece, by region of 1,024 consecutive pieces (where the heavy pieces are)"""
    import matplotlib; matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    from matplotlib.patches import Rectangle, Patch
    REG = 1024; NREG = (PIECES + REG - 1) // REG; W = 64; R = (NREG + W - 1) // W
    sums = {}
    for p, (m0, cy, sec, tr, _pos) in done.items():
        a = sums.setdefault(p // REG, [0, 0.0]); a[0] += 1; a[1] += sec
    fig, ax = plt.subplots(figsize=(9, 9.6), dpi=110)
    for r in range(NREG):
        y, x = divmod(r, W)
        if r in sums:
            mean = sums[r][1] / sums[r][0]
            col = BLUES[next(i for i, (t, _) in enumerate(PBINS) if mean < t)]
        else:
            col = FREE
        ax.add_patch(Rectangle((x + 0.06, y + 0.06), 0.88, 0.88, facecolor=col, linewidth=0))
    ax.set_xlim(0, W); ax.set_ylim(R, 0); ax.set_aspect('equal')
    ax.set_xticks([0, 16, 32, 48, 63]); ax.set_xticklabels(['+0', '+16', '+32', '+48', '+63'], color=INK2, fontsize=8)
    ax.set_yticks([y + 0.5 for y in range(0, R, 8)]); ax.set_yticklabels([f'{y * W * REG:,}' for y in range(0, R, 8)], color=INK2, fontsize=8)
    ax.tick_params(length=0)
    for sp in ax.spines.values(): sp.set_visible(False)
    ax.set_title(f'{TITLE}: where the heavy pieces are ({len(done):,} piece{'s' if len(done) != 1 else ''} measured)\n'
                 'one cell = 1,024 consecutive pieces; colour = mean time per measured piece (one thread); row label = first piece',
                 color=INK, fontsize=10, loc='left')
    h = [Patch(facecolor=FREE, label='no piece measured yet')] + [Patch(facecolor=BLUES[i], label=lab) for i, (_, lab) in enumerate(PBINS)]
    ax.legend(handles=h, loc='upper center', bbox_to_anchor=(0.5, -0.03), ncol=5, frameon=False, fontsize=8, labelcolor=INK)
    fig.tight_layout(); fig.savefig(path, facecolor='white'); plt.close(fig)

if __name__ == '__main__':
    done = load_done(); cyc = load_cycles()
    nd = len(done); secs = sum(v[2] for v in done.values())
    chunks_done = sum(1 for k in range(NCHUNKS) if all(p in done for p in pieces(k)))
    bad = [c for c, ps in cyc.items() if not all(p in done for p in ps)]
    ntr = sum(1 for v in done.values() if v[3])
    nit = open_items() if HUNT else 0
    pos = sum(v[4] for v in done.values())
    lines = ['# ' + ('Mid-hand census (smallest hand 3-17 cards; cuts J0LEAD JSEQ, budget per piece, reruns with larger budgets)' if MID36 else 'Mid-hand hunt (smallest hand 3-17 cards; learned cuts, budget per piece; not exhaustive)' if MID else 'Balanced hunt (learned cuts, budget per piece; not exhaustive)' if HUNT else 'Balanced census') + f' of the full pack at {N} cards: progress', '',
             f'Pieces done: **{nd:,} of {PIECES:,}** ({100.0 * nd / PIECES:.4f} %); complete chunks: {chunks_done:,} of {NCHUNKS:,}.',
             f'CPU time of the pieces done: {secs / 3600:.1f} hours (one thread).'
             + (f' Positions: {pos:.3e}. Of the pieces returned, {nd - ntr:,} are finished and {ntr:,} have work left '
                f'({nit:,} open work items; pieces stopped by a budget without SPLIT count here until a rerun with a larger budget finishes them).' if HUNT else ''), '',
             f'Cycles found: {len(cyc)} (listed in [`cycles.txt`](cycles.txt), with the pieces that found them).', '']
    if bad:
        lines.append(f'Warning: {len(bad)} cycles come from pieces without a done line.')
    print('\n'.join(lines))
    st = chunk_states(done, cyc)
    from collections import Counter
    tab = Counter()
    for kind, secs, hit in st:
        tab[kind if kind != 'done' else 'done, ' + next(lab for t, lab in BINS if secs < t)] += 1
    full = [p for k in range(NCHUNKS) if all(q in done for q in pieces(k)) for p in pieces(k)]
    base = full if full else list(done)
    if len(base) >= 100:
        mean = sum(done[p][2] for p in base) / len(base)
        lines += [f'Estimated total: {mean * PIECES / 3600:,.0f} CPU-hours (one thread), from the mean of '
                  f'{len(base):,} pieces' + ('' if full else ' (no complete chunk yet: a rough figure)') + '.', '']
    lines += ['![Cost map](costmap.png)', '']
    lines += ['![Chunk map](map.png)', '', '| chunks | count |', '|---|---:|']
    for key in ['free', 'claimed'] + ['done, ' + lab for _, lab in BINS]:
        lines.append(f'| {key} | {tab[key]:,} |')
    lines.append('')
    if '--write' in sys.argv:
        draw_map(st, os.path.join(RES, 'map.png'))
        draw_costmap(done, os.path.join(RES, 'costmap.png'))
        open(os.path.join(RES, 'PROGRESS.md'), 'w').write('\n'.join(lines) + '\n')
        with open(os.path.join(RES, 'cycles.txt'), 'w') as o:
            o.write('# cycle (census start)  pieces\n')
            for c in sorted(cyc):
                o.write(c + '  ' + ','.join(map(str, sorted(cyc[c]))) + '\n')
        badge = f'{nd:,}'.replace(',', '%2C')
        rp = os.path.join(ROOT, 'README.md'); s = open(rp).read()
        import re
        name = '36 cards, medium hands, full search' if MID36 else '52 cards, medium hands, quick search' if MID else '52 cards, long hands, quick search' if HUNT else '52 cards, long hands, full search'
        lab = name.replace(',', '%2C').replace(' ', '%20'); tot = f'{PIECES:,}'.replace(',', '%2C'); x = 100 * nd / PIECES
        pc = '0%25' if not nd else '%3C0.1%25' if x < .1 else f'{x:.1f}%25'                     # the text of the badge: 1,234 of 5,678 (21.7%)
        s = re.sub('badge/' + re.escape(lab) + r'-[0-9%A-Fa-z.]+-(?=[a-z]+\))', lambda m: f'badge/{lab}-{badge}%20of%20{tot}%20%28{pc}%29-', s)
        open(rp, 'w').write(s)

"""The numbers and pictures of this page.
  python make_numbers.py collect   plays one round of every cycle of the three cycle banks (facts.c, 8 jobs at once; about two minutes) -> facts.tsv
  python make_numbers.py deals     plays the known infinite deals of the standard pack, and checks the 36-card layouts -> deals.tsv
  python make_numbers.py           draws the pictures. Needs matplotlib."""
import glob, os, random, subprocess, sys
from collections import Counter
from multiprocessing import Pool
from concurrent.futures import ThreadPoolExecutor
HERE = os.path.dirname(os.path.abspath(__file__)); RES = os.path.dirname(HERE)
P = lambda *a: os.path.join(HERE, *a)
NAMES = ['most tricks in a round', 'fewest tricks in a round', 'most cards played in a round', 'fewest cards played in a round', 'biggest trick, cards', 'most courts in one trick', 'largest smallest hand, 1/100 percent of the pack', 'most tricks won in a row', 'largest smallest hand, cards']
LEAST = {1, 3}

def collect():
    exe = P('facts'); subprocess.check_call(['gcc', '-O3', '-o', exe, P('facts.c')])
    files = sorted(f for d in ('cycle_bank', 'cycle_bank_bridge', 'cycle_bank_generated') for f in glob.glob(os.path.join(RES, d, 'bank_0*.gz')))
    with ThreadPoolExecutor(8) as ex: out = list(ex.map(lambda f: subprocess.check_output('zcat "%s" | "%s"' % (f, exe), shell=True, text=True), files))
    os.remove(exe); join('\n'.join(out))

def join(text):
    """adds up the output of facts.c over all files"""
    n = Counter(); rec = {}; cnt = Counter()
    for l in text.split('\n'):
        w = l.split()
        if not w: continue
        pack = ('all packs', 'full pack')[int(w[1])]
        if w[0] == 'N': n[pack] += int(w[2])
        elif w[0] == 'R':
            k, v, c = int(w[2]), int(w[3]), int(w[4]); o = rec.get((pack, k))
            if not c: continue
            if o is None or (v < o[0] if k in LEAST else v > o[0]): rec[pack, k] = [v, c] + w[5:8]
            elif v == o[0]: o[1] += c
        else: cnt[pack, {'T': 'tricks in a round', 'B': 'biggest trick', 'K': 'most courts in one trick'}[w[0]], int(w[2])] += int(w[3])
    with open(P('facts.tsv'), 'w') as f:
        f.write('pack\tfact\tvalue\tcycles\tcards\ttricks\texample\n')
        for p in sorted(n): f.write('%s\tcycles\t\t%d\t\t\t\n' % (p, n[p]))
        for (p, k), r in sorted(rec.items()): f.write('\t'.join([p, NAMES[k]] + list(map(str, r))) + '\n')
        for (p, k, v), c in sorted(cnt.items()): f.write('%s\t%s\t%d\t%d\t\t\t\n' % (p, k, v, c))

def play(deal):
    """(tricks before the loop, tricks in the loop) or None. H: a Queen, King or Ace without a name; None if its name would matter."""
    pay = {'J': 1, 'Q': 2, 'K': 3, 'A': 4, 'H': 2}; pos = tuple(deal.split('/')) + (0,); seen = {}
    while pos not in seen:
        seen[pos] = len(seen); h = pos[:2]; who = pos[2]; i = [0, 0]; pile = ''; own = None; debt = 0
        while True:
            if i[who] == len(h[who]): return None
            c = h[who][i[who]]; i[who] += 1; pile += c
            if c in pay: own, debt, who, last = who, pay[c], 1 - who, c
            elif own is None: who = 1 - who
            else:
                debt -= 1
                if not debt: break
        if last == 'H': return None
        g = [h[0][i[0]:], h[1][i[1]:]]; g[own] += pile; pos = (g[0], g[1], own)
    return seen[pos], len(seen) - seen[pos]

def deals():
    lead = Counter(); size = Counter()
    for l in open(os.path.join(RES, 'standard_pack', 'deals_52_all.txt')):
        if '/' in l: a, b = play(l.strip()); lead[a] += 1; size[b] += 1
    L = [l.split() for l in open(os.path.join(RES, 'INFINITE_PATTERNS_JACK_ONLY.txt')) if l[0] != '#']; L = [w[3] for w in L if w[:2] == ['4', '36']]; random.seed(1); D = []
    for w in L: r = list('QQQQKKKKAAAA'); random.shuffle(r); D += [w, ''.join(r.pop() if c == 'H' else c for c in w)]
    with Pool(8) as p: assert all(p.map(play, D, 50))
    print('36 cards: %d layouts never end whatever the names are; one random order of the names played for each, all infinite' % len(L))
    with open(P('deals.tsv'), 'w') as f:
        f.write('fact\tvalue\tdeals\n')
        for k, c in (('tricks before the loop', lead), ('tricks in the loop', size)):
            for v in sorted(c): f.write('%s\t%d\t%d\n' % (k, v, c[v]))

def draw():
    import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
    BLUE, PALE, INK, MUTED = '#2a78d6', '#b7d3f6', '#0b0b0b', '#6b6a64'
    plt.rcParams.update({'font.size': 10, 'font.family': 'DejaVu Sans'})
    def bars(name, x, y, title, xlabel, ylabel, strong=None, h=3.9, tick=None):
        fig, ax = plt.subplots(figsize=(9, h), layout='constrained')
        ax.bar(range(len(x)), y, width=.74, color=[BLUE if strong is None or i in strong else PALE for i in range(len(x))])
        for i, v in enumerate(y): ax.text(i, v + max(y) * .012, format(v, ',') if v < 1e6 else '%.1f M' % (v / 1e6), ha='center', va='bottom', fontsize=8, color=INK)
        ax.set_xticks(range(len(x)), x); ax.set_yticks([]); ax.set_ylim(0, max(y) * 1.1); [ax.spines[s].set_visible(False) for s in ('top', 'left', 'right')]; ax.spines['bottom'].set_color('#c9c7bf')
        ax.tick_params(length=0, colors=MUTED); ax.set_xlabel(xlabel, color=MUTED, fontsize=9); ax.set_ylabel(ylabel, color=MUTED, fontsize=9); ax.set_title(title, loc='left', fontsize=12, color=INK, pad=12)
        fig.savefig(P(name), dpi=130); plt.close(fig)
    F = [l.rstrip('\n').split('\t') for l in open(P('facts.tsv'))][1:]
    T = {int(r[2]): int(r[3]) for r in F if r[0] == 'full pack' and r[1] == 'tricks in a round'}; top = sorted(sorted(T, key=T.get)[-12:]); rest = sum(T.values()) - sum(T[t] for t in top)
    bars('lengths.png', top + ['%d other\nlengths' % (len(T) - 12)], [T[t] for t in top] + [rest], 'The most common loop lengths, full pack (M = million)', 'tricks in one round of the loop', 'cycles', {i for i, t in enumerate(top) if t in (30, 33, 36, 60, 66, 72, 78)})
    B = {int(r[2]): int(r[3]) for r in F if r[0] == 'full pack' and r[1] == 'biggest trick'}; x = list(range(10, 26))
    bars('biggest_trick.png', ['up to\n10'] + x[1:] + ['26 to\n44', 45], [sum(v for k, v in B.items() if k <= 10)] + [B.get(k, 0) for k in x[1:]] + [sum(v for k, v in B.items() if 25 < k < 45), B[45]], 'The biggest trick of each loop, full pack (M = million)', 'cards in the biggest trick', 'cycles')
    D = [l.split('\t') for l in open(P('deals.tsv'))][1:]; D = [(int(v), int(c)) for k, v, c in D if k == 'tricks before the loop']
    bars('before_the_loop.png', [v for v, _ in D], [c for _, c in D], 'How soon the infinite deals of the standard pack fall into their loop', 'tricks before the loop', 'deals', h=3.4)
    N = []
    for l in open(os.path.join(RES, 'infinite_counts.tsv')):
        w = l.rstrip('\n').split('\t')
        if w[0] == '4' and 24 <= int(w[1]) <= 52: N.append((int(w[1]), int(w[5])))
    N.sort(); bars('deals_36.png', [n for n, _ in N], [c for _, c in N], 'Known infinite deals with equal hands, full pack (M = million)', 'cards in the pack', 'deals', {i for i, (n, _) in enumerate(N) if n == 36})

if __name__ == '__main__':
    a = sys.argv[1] if len(sys.argv) > 1 else ''
    if a == 'collect': collect()
    elif a == 'deals': deals()
    elif a == 'join': join(open(sys.argv[2]).read())
    else: draw()

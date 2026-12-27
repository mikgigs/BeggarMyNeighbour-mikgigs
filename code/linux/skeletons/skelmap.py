"""Step 2: exact relation between the 13-, 26- and 52-trick skeletons (edit alignment of skeleton positions)."""
import io, contextlib
from collections import defaultdict
with contextlib.redirect_stdout(io.StringIO()):
    import std52
from std52 import cycle_of, DEALS
from skel import decompose

sw = lambda s: (s[1], s[0], 1 - s[2])
cyc = {}
for line in open(DEALS):
    line = line.strip()
    if '/' in line:
        p, q = line.split('/')[:2]
        c = cycle_of((p, q, 0))
        cyc.setdefault(min(min(c), min(sw(x) for x in c)), c)

fam = defaultdict(dict)   # ps -> sid -> trajectory (positions, leader first)
for key, c in cyc.items():
    if len(c) in (31, 62):
        continue
    D = decompose({'P': key[0], 'Q': key[1], 'lead': key[2]})
    fs = set(D['free']); rk = D['rank']
    traj = []
    for t in range(D['ps']):
        a, b, p = D['seqs'][t]
        A = ''.join('*' if x in fs else rk[x] for x in a)
        B = ''.join('*' if x in fs else rk[x] for x in b)
        traj.append((A, B) if p == 0 else (B, A))    # leader's hand first
    sid = min(traj)
    fam[D['ps']][sid] = traj


def align(x, y):
    n, m = len(x), len(y)
    D = [[0] * (m + 1) for _ in range(n + 1)]
    for i in range(n + 1): D[i][0] = i
    for j in range(m + 1): D[0][j] = j
    for i in range(1, n + 1):
        for j in range(1, m + 1):
            D[i][j] = min(D[i - 1][j] + 1, D[i][j - 1] + 1, D[i - 1][j - 1] + (x[i - 1] != y[j - 1]))
    ops = []; i, j = n, m
    while i or j:
        if i and j and D[i][j] == D[i - 1][j - 1] + (x[i - 1] != y[j - 1]):
            if x[i - 1] != y[j - 1]: ops.append(f'sub {x[i-1]}->{y[j-1]} @{i-1}')
            i -= 1; j -= 1
        elif i and D[i][j] == D[i - 1][j] + 1:
            ops.append(f'del {x[i-1]} @{i-1}'); i -= 1
        else:
            ops.append(f'ins {y[j-1]} @{i}'); j -= 1
    return D[n][m], ops[::-1]


swapQA = str.maketrans('QA', 'AQ')
for src, dst, f in ((13, 26, lambda s: s.translate(swapQA)), (26, 52, lambda s: s), (13, 52, lambda s: s.translate(swapQA))):
    best = None
    for s1, t1 in fam[src].items():
        for s2, t2 in fam[dst].items():
            for x in t1:
                xs = f(x[0]) + '/' + f(x[1])
                for y in t2:
                    ys = y[0] + '/' + y[1]
                    d, ops = align(xs, ys)
                    if best is None or d < best[0]:
                        best = (d, xs, ys, ops)
    print(f'\n{src} -> {dst}' + (' (after Q<->A swap)' if src == 13 else '') + f': smallest edit distance {best[0]}')
    print('  from', best[1]); print('  to  ', best[2]); print('  edits', best[3])

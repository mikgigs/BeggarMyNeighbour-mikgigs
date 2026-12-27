"""Validate and measure the backward squeeze for small hand J- at 52 cards, full pack 4 each."""
import sys, gzip, random, time, collections
from fractions import Fraction
sys.path.insert(0, '/tmp/bmn_scratch/back')
sys.path.insert(0, './code/gpu_bmn')
import process_skeleton as ps
from backsq import judge
import multiprocessing as mp
PACK = 'AAAAJJJJKKKKQQQQ'


def val(key):
    a, b = key.split('/'); st = ps.loop_of((a, b, 0)); bad = []; n = 0
    if not st: return 0, []
    for x, y, p in st:
        big, small = (x, y) if p == 0 else (y, x)          # mover first: big leads
        if small != 'J-': continue
        n += 1
        for L in (4, 6, 8, 10, 12, 14):
            if L <= len(big) and judge('J-', big[-L:], 60) == 'dead': bad.append((key, big[-L:])); break
    return n, bad


def explore(args):
    """exact weight of dead suffixes, building the suffix right to left from tail T, up to length Lmax"""
    T, cnt, Lmax = args
    tot = sum(cnt.values())
    dead = Fraction(0); live = Fraction(0)
    stack = [(T, Fraction(1), cnt)]
    while stack:
        s, w, c = stack.pop()
        r = judge('J-', s, 60)
        if r == 'dead': dead += w; continue
        if len(s) >= Lmax: live += w; continue
        left = sum(c.values())
        for ch, k in c.items():
            if k: stack.append((ch + s, w * Fraction(k, left), dict(c, **{ch: k - 1})))
    return T, float(dead), float(live)


def main():
    mode = sys.argv[1]
    if mode == 'val':
        keys = []
        for f in ('bank_05.txt.gz', 'bank_06.txt.gz'):
            for l in gzip.open('./results/cycle_bank/' + f, 'rt'):
                x = l.split()
                if x[1] == PACK and x[2] == '52': keys.append((x[4], x[0]))
        yes = [k for r, k in keys if r == 'yes']; other = [k for r, k in keys if r != 'yes']
        random.Random(1).shuffle(other); sel = yes + other[:20000]
        tot = 0; bad = []
        with mp.Pool(4) as pool:
            for n, b in pool.imap_unordered(val, sel, chunksize=32): tot += n; bad += b
        print(f'validation: {len(sel)} cycles ({len(yes)} reachable), {tot} J- junction positions, DEAD suffixes found: {len(bad)}', bad[:5])
    else:
        Lmax = int(sys.argv[2]); out = []
        base = {'-': 36, 'J': 4, 'Q': 4, 'K': 4, 'A': 4}
        base['J'] -= 1; base['-'] -= 1                          # small hand J-
        jobs = []
        for T in ('J-', 'Q--', 'K---', 'A----'):
            c = dict(base)
            for ch in T: c[ch] -= 1
            jobs.append((T, c, Lmax))
        t0 = time.time()
        with mp.Pool(4) as pool:
            for T, dd, lv in pool.imap_unordered(explore, jobs):
                print(f'J-/{T}: suffix length <= {Lmax}: dead share {dd:.4f}, live {lv:.4f}', flush=True)
        print(f'{time.time() - t0:.0f}s')


if __name__ == '__main__':
    main()

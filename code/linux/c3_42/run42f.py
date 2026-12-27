"""3 courts (J, Q, K, A x 3), 41/42/43 cards: GPU frames built from the known full-pack cycles at 39-45.
A frame = one position of a seed cycle where the leader holds the big hand and the other hand has <= 7
cards: other hand O fixed, last cards T of the big hand fixed, X = every arrangement of the remaining cards (25 or 28).
Cycles at 42 are rewound to 21/21 deals; new cycles at 41/43 are stepped to 42 by one blank and those are rewound.
Results are copied to code/linux/c3_42/ at the end."""
import sys, os, glob, subprocess, time, collections
import multiprocessing as mp
from math import factorial
SC = '/tmp/bmn_scratch'
REPO = './'
XS = int(sys.argv[1]) if len(sys.argv) > 1 and __name__ == '__main__' else 25   # free cards per frame (25 or 28)
D = f'{SC}/f42/x{XS}'; os.makedirs(D, exist_ok=True)
sys.path.insert(0, SC); sys.path.insert(0, f'{REPO}/code/gpu_bmn')
import process_skeleton as ps

LOG = open(f'{D}/run42f.log', 'a')
def log(s):
    LOG.write(f'{time.strftime("%H:%M:%S")} {s}\n'); LOG.flush()
key = lambda st: min(((a, b) if p == 0 else (b, a)) for a, b, p in st)


def mn(c):
    r = factorial(sum(c))
    for x in c: r //= factorial(x)
    return r


def frames():
    seeds = [l.split() for l in open(f'{SC}/c3seeds.txt')]
    pairs = set(); seedkeys = set()
    for k, n in seeds:
        a, b = k.split('/'); st = ps.loop_of((a, b, 0))
        seedkeys.add(key(st))
        for x, y, p in st:
            M, W = (x, y) if p == 0 else (y, x)          # mover's hand, waiting hand
            if len(W) <= 7: pairs.add((W, M, 0))         # big hand plays first
            if len(M) <= 7: pairs.add((M, W, 1))         # small hand plays first
    out = set()
    for small, big, start in pairs:
        for N in (41, 42, 43):
            for X in (25, 28):
                LT = N - len(small) - X
                if LT < 1 or LT > len(big): continue
                T = big[-LT:]
                u = collections.Counter(T + small)
                cnt = (N - 12 - u['-'], 3 - u['J'], 3 - u['Q'], 3 - u['K'], 3 - u['A'])
                if min(cnt) < 0 or sum(cnt) != X: continue
                out.add((X, N, T, small, cnt, start))
    return sorted(out), seedkeys


def step42(item):
    """one-blank steps of a 41/43 cycle into 42 (as odd_step42.py), every position, every place; returns 42 cycles"""
    k, n = item
    a0, b0 = k.split('/'); st = ps.loop_of((a0, b0, 0)); res = {}
    for a, b, p in st:
        s = a + b; cut = len(a); cands = []
        if n == 41:
            for i in range(len(s) + 1):
                t = s[:i] + '-' + s[i:]
                for c in ({cut, cut + 1} if i == cut else {cut + (i < cut)}):
                    cands.append((t[:c], t[c:]))
        else:
            for i, ch in enumerate(s):
                if ch == '-':
                    t = s[:i] + s[i + 1:]; c = cut - 1 if i < cut else cut
                    cands.append((t[:c], t[c:]))
        for u, v in cands:
            if not u or not v: continue
            s2 = ps.loop_of((u, v, p))
            if s2: res[key(s2)] = len(s2)
    return res


def rew(c):
    st = ps.loop_of((c[0], c[1], 0))
    dl, comp = ps.rewind(st, 21, 600)
    good = sorted(d for d in dl if ps.loop_of((d[:21], d[21:], 0)))   # replayed: really infinite
    return c, len(st), comp, good


def main():
    FR, seedkeys = frames()
    FR = [f for f in FR if f[0] == XS]
    tot = sum(mn(f[4]) for f in FR)
    log(f'{len(FR)} frames, {tot:.3e} arrangements; seeds {len(seedkeys)} cycles')
    found = {41: collections.Counter(), 42: collections.Counter(), 43: collections.Counter()}
    T0 = time.time(); doneA = 0
    for i, (X, N, T, O, cnt, start) in enumerate(FR):
        d = f'{D}/fr{i:03d}'; os.makedirs(d, exist_ok=True)
        if not os.path.exists(f'{d}/ok'):
            r = subprocess.run([f'{SC}/perm/frame_enum_gpu2', '', T, O] + [str(c) for c in cnt] + ['30000', '16', 'g', str(start)],
                               cwd=d, stderr=open(f'{d}/run.log', 'w'))
            if r.returncode == 0: open(f'{d}/ok', 'w').write(f'{X} {N} {T} {O} {cnt} {start}\n')
            else: log(f'frame {i} exit {r.returncode}'); continue
        bad = 0
        for f in glob.glob(f'{d}/g.*.cand'):
            for x in open(f):
                x = x.strip()
                if not x: continue
                st = ps.loop_of((x + T, O, start))
                if not st: bad += 1; continue
                found[N][key(st)] += 1
        doneA += mn(cnt); el = time.time() - T0
        if bad: log(f'frame {i}: {bad} candidates not infinite on replay')
        if (i + 1) % 20 == 0 or i + 1 == len(FR):
            log(f'frames {i + 1}/{len(FR)}, cycles 41/42/43: {len(found[41])}/{len(found[42])}/{len(found[43])}, '
                f'{el / 60:.0f} min, ETA {el / max(doneA, 1) * (tot - doneA) / 60:.0f} min')
    new41 = [c for c in found[41] if c not in seedkeys]; new43 = [c for c in found[43] if c not in seedkeys]
    log(f'GPU done: 41: {len(found[41])} cycles ({len(new41)} not in bank), 42: {len(found[42])}, 43: {len(found[43])} ({len(new43)} not in bank)')
    with open(f'{D}/cycles.txt', 'w') as f:
        for N in (41, 42, 43):
            for c in found[N]:
                f.write(f'{N} {c[0]}/{c[1]} {len(ps.loop_of((c[0], c[1], 0)))} {"bank" if c in seedkeys else "new"}\n')
    # step the 41/43 cycles (all of them, cheap) into 42
    c42 = {c: 'frame' for c in found[42]}
    items = [(f'{c[0]}/{c[1]}', N) for N in (41, 43) for c in found[N]]
    with mp.Pool(4) as pool:
        for res in pool.imap_unordered(step42, items):
            for c in res: c42.setdefault(c, 'step')
    log(f'42-card cycles: {len(c42)} ({sum(v == "frame" for v in c42.values())} from frames, {sum(v == "step" for v in c42.values())} from one-blank steps)')
    reach = 0; cut = 0; deals = []
    with mp.Pool(4) as pool, open(f'{D}/rewind42.txt', 'w') as fr:
        for c, T, comp, good in pool.imap_unordered(rew, list(c42)):
            cut += not comp
            fr.write(f'{c[0]}/{c[1]} {T} {c42[c]} {"complete" if comp else "cut"} {len(good)}\n'); fr.flush()
            if good:
                reach += 1; deals += [(c, d) for d in good]
                with open(f'{D}/DEALS_c3_42.txt', 'a') as fd:
                    for d in good: fd.write(f'{d[:21]}/{d[21:]} cycle {c[0]}/{c[1]} tricks {T}\n')
                log(f'EQUAL 42 DEAL: {good[0][:21]}/{good[0][21:]}')
    log(f'rewinds: {len(c42)}, incomplete {cut}, reachable {reach}, deals {len(deals)}')
    import shutil
    out = f'{REPO}/code/linux/c3_42'; os.makedirs(out, exist_ok=True)
    files = []
    shutil.copy(f'{SC}/f42/run42f.py', f'{out}/run42f.py'); files.append('code/linux/c3_42/run42f.py')
    shutil.copy(f'{SC}/perm/frame_enum_gpu2.cu', f'{out}/frame_enum_gpu2.cu'); files.append('code/linux/c3_42/frame_enum_gpu2.cu')
    for name in ('cycles.txt', 'rewind42.txt') + (('DEALS_c3_42.txt',) if deals else ()):
        shutil.copy(f'{D}/{name}', f'{out}/x{XS}_{name}'); files.append(f'code/linux/c3_42/x{XS}_{name}')
    head = ('GAP CLOSED? 3 courts 42: EQUAL DEALS FOUND (replayed infinite) - see code/linux/c3_42/DEALS_c3_42.txt. ' if deals else '')
    log('all finished')


if __name__ == '__main__':
    main()

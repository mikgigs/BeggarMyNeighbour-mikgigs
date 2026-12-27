"""Wildcard (L8) frames at 42 cards, 3 courts (J, Q, K, A x 3); resumable.
Frames from the known 3-court cycles at 39-45: a position with one hand <= 7 cards gives the fixed small hand O and the
fixed end block T of the big hand; X = the rest, enumerated with blanks and Jacks real and the Q/K/A as wildcards W
(level 0) or with exactly one Q/K/A real (level 1). W-cycles are expanded into real cycles (pen > d(W)); every
42-card cycle is rewound to 21/21 deals; deals replayed by two simulators. Results are copied to code/linux/c3_42/ at the end, at once on a deal."""
import sys, os, glob, subprocess, time, collections
import multiprocessing as mp
from math import factorial
SC = '/tmp/bmn_scratch'
REPO = './'; D = f'{SC}/w42b'
sys.path.insert(0, SC); sys.path.insert(0, f'{SC}/wild'); sys.path.insert(0, f'{REPO}/code/gpu_bmn')
import process_skeleton as ps
LOG = open(f'{D}/w42.log', 'a')
def log(s): LOG.write(f'{time.strftime("%H:%M:%S")} {s}\n'); LOG.flush()


def mn(c):
    r = factorial(sum(c))
    for x in c: r //= factorial(x)
    return r


def jobs():
    pairs = set()
    for l in open(f'{SC}/c3seeds.txt'):
        k, n = l.split(); a, b = k.split('/')
        for x, y, p in ps.loop_of((a, b, 0)):
            M, Wh = (x, y) if p == 0 else (y, x)
            if len(Wh) <= 7: pairs.add((Wh, M, 0))
            if len(M) <= 7: pairs.add((M, Wh, 1))
    out = set()
    for X in range(28, 40, 2):
        for small, big, start in pairs:
            LT = 42 - len(small) - X
            if LT < 1 or LT > len(big): continue
            T = big[-LT:]; u = collections.Counter(T + small)
            rem = {c: 3 - u[c] for c in 'QKA'}; bl = 30 - u['-']; J = 3 - u['J']
            if min(bl, J, *rem.values()) < 0: continue
            wranks = ''.join(c * rem[c] for c in 'QKA')
            out.add((0, X, T, small, start, (bl, J, 0, 0, 0, len(wranks)), wranks))
            if X <= 32:
                for i, c in enumerate('QKA'):
                    if rem[c]:
                        cnt = [bl, J, 0, 0, 0, len(wranks) - 1]; cnt[2 + i] = 1
                        out.add((1, X, T, small, start, tuple(cnt), wranks.replace(c, '', 1)))
    return sorted(out, key=lambda j: (j[0], mn(j[5])))


def post(job_and_cands):
    (lvl, X, T, O, start, cnt, wranks), cands = job_and_cands
    real = {}; wc = 0; empty = 0
    for x in cands:
        r = W.wcycle(x + T, O, start)
        if r is None: continue
        wc += 1; st, per, dW = r
        e = W.expand(st, dW, wranks)
        good = {k: v for k, v in e.items() if k[0] != 'NOT A CYCLE'}
        if not good: empty += 1
        real.update(good)
    return wc, empty, real


def rew(c):
    st = ps.loop_of((c[0], c[1], 0))
    dl, comp = ps.rewind(st, 21, 600)
    good = sorted(d for d in dl if ps.loop_of((d[:21], d[21:], 0)) and W.wcycle(d[:21], d[21:], 0))
    return c, len(st), comp, good, max(min(len(a), len(b)) for a, b, _ in st)


def main():
    J = jobs(); tot = sum(mn(j[5]) for j in J)
    log(f'{len(J)} jobs (level 0: {sum(j[0] == 0 for j in J)}, level 1: {sum(j[0] == 1 for j in J)}), {tot:.3e} arrangements')
    cyc = {}; wtot = 0; emp = 0; t0 = time.time(); done = 0
    pool = mp.Pool(3)
    for i, j in enumerate(J):
        lvl, X, T, O, start, cnt, wranks = j
        d = f'{D}/j{i:04d}'; os.makedirs(d, exist_ok=True)
        if not os.path.exists(f'{d}/ok'):
            r = subprocess.run([f'{SC}/perm/frame_enum_w2', '', T, O] + [str(c) for c in cnt] + ['30000', '8', 'g', str(start)],
                               cwd=d, stderr=open(f'{d}/run.log', 'w'))
            if r.returncode: log(f'job {i} exit {r.returncode}'); continue
            open(f'{d}/ok', 'w').write(repr(j) + '\n')
        cands = [x.strip() for f in glob.glob(f'{d}/g.*.cand') for x in open(f) if x.strip()]
        if cands:
            wc, empty, real = post((j, cands)); wtot += wc; emp += empty
            for k, v in real.items(): cyc.setdefault(k, (v, i))
        done += mn(cnt)
        if (i + 1) % 25 == 0 or i + 1 == len(J):
            el = time.time() - t0
            log(f'jobs {i + 1}/{len(J)}, W-cycles {wtot} (no allowed placement {emp}), real 42-card cycles {len(cyc)}, {el / 60:.0f} min, ETA {el / max(done, 1) * (tot - done) / 60:.0f} min')
    log(f'GPU done: {len(cyc)} distinct 42-card cycles')
    reach = 0; cut = 0; deals = []
    with open(f'{D}/cycles42.txt', 'w') as fc, open(f'{D}/rewind42.txt', 'w') as fr:
        for c, Tn, comp, good, closest in pool.imap_unordered(rew, list(cyc)):
            cut += not comp
            fc.write(f'{c[0]}/{c[1]} {Tn} closest {closest} job {cyc[c][1]}\n')
            fr.write(f'{c[0]}/{c[1]} {"complete" if comp else "cut"} {len(good)}\n'); fr.flush()
            if good:
                reach += 1; deals += good
                with open(f'{D}/DEALS_c3_42_wild.txt', 'a') as fd:
                    for g in good: fd.write(f'{g[:21]}/{g[21:]} cycle {c[0]}/{c[1]}\n')
                import shutil; out = f'{REPO}/code/linux/c3_42'; os.makedirs(out, exist_ok=True)
                shutil.copy(f'{D}/DEALS_c3_42_wild.txt', f'{out}/DEALS_c3_42_wild.txt')
    pool.close()
    log(f'rewinds {len(cyc)}, cut {cut}, reachable {reach}, deals {len(deals)}')
    import shutil; out = f'{REPO}/code/linux/c3_42'; os.makedirs(out, exist_ok=True); files = []
    for name in ('w42b.py', 'cycles42.txt', 'rewind42.txt'):
        shutil.copy(f'{D}/{name}', f'{out}/wild_{name}'); files.append(f'code/linux/c3_42/wild_{name}')
    log('all finished')


if __name__ == '__main__':
    main()

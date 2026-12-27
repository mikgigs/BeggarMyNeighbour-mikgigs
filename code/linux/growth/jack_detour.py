"""Jack detour: the 258 full-pack deal cycles at 52 minus one 'J' and one blank give 88 deal cycles of the 3-Jack pack
(AAAAJJJKKKKQQQQ) at 50; minus 2 blanks, 57 at 48; nothing at 46 (bank-free test, shrinkc). Q, K, A cannot be removed.
Here: closure in the 3-Jack pack at 48 and 50 (one move of any kind, insert5 15; and 2 blanks inserted 48->50, grow2 102),
rewind every new cycle; then insert 'J' + 1 blank (grow2 211) into every 3-Jack deal cycle at 50 -> full pack 52,
keep cycles not in the bank nor ALL_NEW_52, rewind. Output: sizes/jack/."""
import sys, subprocess, collections, time, os
from multiprocessing import Pool
sys.path.insert(0, './code/gpu_bmn')
sys.path.insert(0, '/tmp/bmn_scratch')
import process_skeleton as ps
R = './'; G = R + 'code/linux/growth/'; J = G + 'sizes/jack/'
P3 = 'AAAAJJJKKKKQQQQ'; P4 = 'AAAAJJJJKKKKQQQQ'
key = lambda st: min(((a, b) if p == 0 else (b, a)) for a, b, p in st)
def log(*a):
    s = time.strftime('%H:%M:%S ') + ' '.join(map(str, a)); print(s, flush=True)
    with open(J + 'LOG.txt', 'a') as f: f.write(time.strftime('%Y-%m-%d ') + s + '\n')
def kv(pos):
    a, b = pos.split('/'); st = ps.loop_of((a, b, 0))
    return (key(st), len(st)) if st and (a, b, 0) in st else None
def rw(k):
    n = len(k[0]) + len(k[1]); st = ps.loop_of((k[0], k[1], 0)); deals, complete = ps.rewind(st, n // 2, 120)
    return k, ('deal' if deals else ('no' if complete else 'open')), (sorted(deals)[0] if deals else '-')
def run(args): subprocess.run(args, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
def save(fn, pack, d):
    with open(fn, 'w') as f:
        f.write('# key pack n tricks reach deal\n')
        for k, (t, r, dl) in sorted(d.items()): f.write(f'{k[0]}/{k[1]} {pack} {len(k[0]) + len(k[1])} {t} {r} {dl}\n')

os.makedirs(J, exist_ok=True); os.chdir('/tmp/bmn_scratch/full')
with Pool(26) as pool:
    known = {}                                     # 3-Jack cycles: key -> (tricks, reach, deal)
    seed = [l.split()[0] for l in open('j50.txt')] + [l.split()[0] for l in open('lin48.txt')]
    front = []
    for x in pool.imap_unordered(kv, seed): known[x[0]] = (x[1], 'deal', '-'); front.append(x[0])
    log(f'seed: {len(known)} 3-Jack deal cycles (88 at 50, 57 at 48)')
    for rnd in range(1, 9):
        cands = []
        for N in (48, 50):
            fr = [f'{a}/{b}' for a, b in front if len(a) + len(b) == N]
            if not fr: continue
            open('jfront.txt', 'w').write('\n'.join(fr) + '\n')
            run(['./insert5', '15', '1', P3, str(N), '100000', '26', 'jout.txt', 'jfront.txt']); cands += [l.split()[0] for l in open('jout.txt')]
            if N == 48:
                run(['./grow2', '102', '1', P3, '50', '100000', '26', 'jout.txt', 'jfront.txt']); cands += [l.split()[0] for l in open('jout.txt')]
        fresh = {}
        for x in pool.imap_unordered(kv, cands, chunksize=8):
            if x and x[0] not in known and x[0] not in fresh: fresh[x[0]] = x[1]
        rc = collections.Counter()
        for k, r, d in pool.imap_unordered(rw, list(fresh), chunksize=2): known[k] = (fresh[k], r, d); rc[r] += 1
        log(f'round {rnd}: candidates {len(cands)}, new 3-Jack cycles {len(fresh)}, reach {dict(rc)}, '
            f'sizes {dict(collections.Counter(len(a) + len(b) for a, b in fresh))}')
        front = [k for k in fresh if known[k][1] == 'deal']
        if not front: break
    save(J + 'jack3_cycles.txt', P3, known)
    d50 = [f'{a}/{b}' for (a, b), v in known.items() if v[1] == 'deal' and len(a) + len(b) == 50]
    open('jfront.txt', 'w').write('\n'.join(d50) + '\n')
    run(['./grow2', '211', '1', P4, '52', '100000', '27', 'jout.txt', 'jfront.txt'])
    old = set()
    for l in open(G + 'ALL_NEW_52.txt'):
        if not l.startswith('#'): old.add(tuple(l.split()[0].split('/')))
    cands = [l.split()[0] for l in open('jout.txt')]; fresh = {}
    for x in pool.imap_unordered(kv, cands, chunksize=8):
        if x and x[0] not in old and x[0] not in fresh: fresh[x[0]] = x[1]
    res = {}; rc = collections.Counter()
    for k, r, d in pool.imap_unordered(rw, list(fresh), chunksize=2): res[k] = (fresh[k], r, d); rc[r] += 1
    save(J + 'new_52_jack.txt', P4, res)
    c3 = collections.Counter(v[1] for v in known.values())
    line = (f'3-Jack pack: {len(known)} cycles {dict(c3)}; J+blank inserted into {len(d50)} 3-Jack deal cycles at 50 -> '
            f'{len(res)} new full-pack 52-card cycles, reach {dict(rc)}')
    log(line)
log('done')

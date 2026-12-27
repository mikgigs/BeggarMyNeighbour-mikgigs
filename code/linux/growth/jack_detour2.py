"""Jack detour at mid sizes. For each full-pack size N: all full-pack deal cycles at N (census 'yes' + new files 'deal')
-> delete 'J' + 1 blank (shrinkc, bank-free, all shrunk cycles) -> 3-Jack cycles at N-2, rewound -> closure in the
3-Jack pack at N-2 (insert5 15, one move, rounds until no new deal cycle) -> insert 'J' + 1 blank (grow2 211) into every
3-Jack deal cycle -> full pack at N; keep cycles not in the bank nor in any new file; rewind. Output sizes/jack/.
Usage: jack_detour2.py N..."""
import sys, subprocess, collections, time, os, glob
from multiprocessing import Pool
sys.path.insert(0, './code/gpu_bmn')
sys.path.insert(0, '/tmp/bmn_scratch')
import process_skeleton as ps
SC = '/tmp/bmn_scratch'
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
def run(args, env=None): subprocess.run(args, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, env=env)
def save(fn, pack, d):
    with open(fn, 'w') as f:
        f.write('# key pack n tricks reach deal\n')
        for k, (t, r, dl) in sorted(d.items()): f.write(f'{k[0]}/{k[1]} {pack} {len(k[0]) + len(k[1])} {t} {r} {dl}\n')
def newfiles(N):
    return glob.glob(G + f'sizes/new_{N}*.txt') + ([G + 'new_36_round0.txt'] if N == 36 else []) + ([G + 'ALL_NEW_52.txt'] if N == 52 else [])
def absorb(pool, cands, known):
    fresh = {}
    for x in pool.imap_unordered(kv, cands, chunksize=16):
        if x and x[0] not in known and x[0] not in fresh: fresh[x[0]] = x[1]
    out = {}
    for k, r, d in pool.imap_unordered(rw, list(fresh), chunksize=4): out[k] = (fresh[k], r, d)
    return out

os.makedirs(J, exist_ok=True); os.chdir(SC + '/full')
with Pool(26) as pool:
    for N in map(int, sys.argv[1:]):
        seeds = set()
        for l in open(SC + f'/census/call/{P4}_n{N}.tsv'):
            x = l.split('\t')
            if x[1] == 'yes': seeds.add(x[0])
        full_known = {tuple(l.split('\t')[0].split('/')) for l in open(SC + f'/census/call/{P4}_n{N}.tsv')}
        for fn in newfiles(N):
            for l in open(fn):
                x = l.split()
                if l.startswith('#') or len(x) < 5: continue
                full_known.add(tuple(x[0].split('/')))
                if x[4] == 'deal': seeds.add(x[0])
        open('jseed.txt', 'w').write('\n'.join(sorted(seeds)) + '\n')
        log(f'{N}: {len(seeds)} full-pack deal cycles; deleting J + 1 blank')
        run(['./shrinkc', str(N), 'J', '1', '100000', '27', 'jshr.txt', 'jseed.txt'], env=dict(os.environ, ALL='1'))
        known = absorb(pool, [l.split()[0] for l in open('jshr.txt')], {})
        log(f'{N}: 3-Jack cycles at {N - 2}: {len(known)}, reach {dict(collections.Counter(v[1] for v in known.values()))}')
        front = [k for k, v in known.items() if v[1] == 'deal']
        for rnd in range(1, 5):
            if not front: break
            open('jfront.txt', 'w').write('\n'.join(f'{a}/{b}' for a, b in front) + '\n')
            run(['./insert5', '15', '1', P3, str(N - 2), '100000', '27', 'jout.txt', 'jfront.txt'])
            new = absorb(pool, [l.split()[0] for l in open('jout.txt')], known); known.update(new)
            log(f'{N}: closure round {rnd}: new 3-Jack cycles {len(new)}, reach {dict(collections.Counter(v[1] for v in new.values()))}')
            front = [k for k, v in new.items() if v[1] == 'deal']
        save(J + f'jack3_{N - 2}.txt', P3, known)
        d3 = [f'{a}/{b}' for (a, b), v in known.items() if v[1] == 'deal']
        open('jfront.txt', 'w').write('\n'.join(d3) + '\n')
        run(['./grow2', '211', '1', P4, str(N), '100000', '28', 'jout.txt', 'jfront.txt'])
        res = absorb(pool, [l.split()[0] for l in open('jout.txt')], full_known)
        save(J + f'new_{N}_jack.txt', P4, res)
        if res:      # also visible to the other new-file readers at this size
            save(G + f'sizes/new_{N}_jackdetour.txt', P4, res)
        c3 = collections.Counter(v[1] for v in known.values()); rc = collections.Counter(v[1] for v in res.values())
        line = (f'{N} cards: {len(seeds)} full-pack deal cycles -> 3-Jack pack at {N - 2}: {len(known)} cycles {dict(c3)}; '
                f'J+blank back into {len(d3)} 3-Jack deal cycles -> {len(res)} NEW full-pack {N}-card cycles, reach {dict(rc)}')
        log(line)
log('jack_detour2 done')

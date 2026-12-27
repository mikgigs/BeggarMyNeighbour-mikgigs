"""Pack bridges. A free court (penalty never completed, at most d blanks paid) can take any rank with pen > d: the cycle
stays a cycle, now in a neighbouring pack (one rank more, one less). Out: every full-pack deal cycle at size N, every
free court, every other admissible rank -> cycles of neighbouring packs. Explore: closure in each neighbouring pack
(insert5 15, one move, ROUNDS rounds, all new cycles as frontier). Back: change one court of the extra rank into the
missing rank (grow2 3xy, any court, played out) -> full pack; keep cycles not in the bank nor any new file; rewind.
Usage: bridge.py ROUNDS N...   Output: sizes/bridge/, per size."""
import sys, subprocess, collections, time, os, glob
from multiprocessing import Pool
SC = '/tmp/bmn_scratch'
sys.path.insert(0, SC); sys.path.insert(0, './code/gpu_bmn'); sys.path.insert(0, SC + '/perm')
from skel import decompose
import process_skeleton as ps
R = './'; G = R + 'code/linux/growth/'; B = G + 'sizes/bridge/'
P4 = 'AAAAJJJJKKKKQQQQ'; PEN = {'J': 1, 'Q': 2, 'K': 3, 'A': 4}; NUM = {'J': 1, 'Q': 2, 'K': 3, 'A': 4}
key = lambda st: min(((a, b) if p == 0 else (b, a)) for a, b, p in st)
def log(*a):
    s = time.strftime('%H:%M:%S ') + ' '.join(map(str, a)); print(s, flush=True)
    with open(B + 'LOG.txt', 'a') as f: f.write(time.strftime('%Y-%m-%d ') + s + '\n')
def kv(pos):
    a, b = pos.split('/'); st = ps.loop_of((a, b, 0))
    return (key(st), len(st)) if st and (a, b, 0) in st else None
def rw(k):
    n = len(k[0]) + len(k[1]); st = ps.loop_of((k[0], k[1], 0)); deals, complete = ps.rewind(st, n // 2, 120)
    return k, ('deal' if deals else ('no' if complete else 'open')), (sorted(deals)[0] if deals else '-')
def run(args): subprocess.run(args, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
def out_moves(k):
    """all cycles obtained by changing one free court's rank; returns [(pack', position)]"""
    p, q = k.split('/')
    try: D = decompose({'P': p, 'Q': q, 'lead': 0})
    except Exception: return []
    rk = D['rank']; a, b, l = D['seqs'][0]
    lay = list(a) + list(b) if l == 0 else list(b) + list(a); L = len(a) if l == 0 else len(b)
    s = [rk[c] for c in lay]; res = []
    for i, c in enumerate(lay):
        if c not in D['d']: continue
        for r in 'JQKA':
            if r != s[i] and PEN[r] > D['d'][c]:
                t = s[:]; t[i] = r; pk = sorted(P4); pk.remove(s[i]); pk.append(r)
                res.append((''.join(sorted(pk)), ''.join(t[:L]) + '/' + ''.join(t[L:])))
    return res
def newfiles(N):
    return glob.glob(G + f'sizes/new_{N}*.txt') + ([G + 'new_36_round0.txt'] if N == 36 else []) + ([G + 'ALL_NEW_52.txt'] if N == 52 else [])

os.makedirs(B, exist_ok=True); os.chdir(SC + '/full')
ROUNDS = int(sys.argv[1])
with Pool(26) as pool:
    for N in map(int, sys.argv[2:]):
        seeds = set(); full_known = set()
        for l in open(SC + f'/census/call/{P4}_n{N}.tsv'):
            x = l.split('\t'); full_known.add(tuple(x[0].split('/')))
            if x[1] == 'yes': seeds.add(x[0])
        for fn in newfiles(N):
            for l in open(fn):
                x = l.split()
                if l.startswith('#') or len(x) < 5: continue
                full_known.add(tuple(x[0].split('/')))
                if x[4] == 'deal': seeds.add(x[0])
        bypack = collections.defaultdict(set)
        for lst in pool.imap_unordered(out_moves, sorted(seeds), chunksize=16):
            for pk, pos in lst: bypack[pk].add(pos)
        log(f'{N}: {len(seeds)} full-pack deal cycles -> out moves into {len(bypack)} packs: ' +
            ', '.join(f'{pk}:{len(v)}' for pk, v in sorted(bypack.items(), key=lambda t: -len(t[1]))))
        allres = {}; summary = []
        for pk, poss in sorted(bypack.items(), key=lambda t: -len(t[1])):
            known = {}
            for x in pool.imap_unordered(kv, sorted(poss), chunksize=16):
                if x: known[x[0]] = x[1]
            seed_n = len(known); front = list(known)
            for rnd in range(ROUNDS):
                if not front: break
                open('bfront.txt', 'w').write('\n'.join(f'{a}/{b}' for a, b in front) + '\n')
                run(['./insert5', '15', '1', pk, str(N), '100000', '27', 'bout.txt', 'bfront.txt'])
                new = {}
                for x in pool.imap_unordered(kv, [l.split()[0] for l in open('bout.txt')], chunksize=16):
                    if x and x[0] not in known and x[0] not in new: new[x[0]] = x[1]
                known.update(new); front = list(new)
            with open(B + f'{pk}_n{N}.txt', 'w') as f:
                for (a, b), t in sorted(known.items()): f.write(f'{a}/{b} {pk} {N} {t}\n')
            extra = [r for r in 'JQKA' if pk.count(r) > 4][0]; miss = [r for r in 'JQKA' if pk.count(r) < 4][0]
            open('bfront.txt', 'w').write('\n'.join(f'{a}/{b}' for a, b in known) + '\n')
            run(['./grow2', f'3{NUM[extra]}{NUM[miss]}', '1', P4, str(N), '100000', '28', 'bout.txt', 'bfront.txt'])
            back = 0
            for x in pool.imap_unordered(kv, [l.split()[0] for l in open('bout.txt')], chunksize=16):
                if x and x[0] not in full_known and x[0] not in allres: allres[x[0]] = x[1]; back += 1
            s = f'{pk}: {seed_n} bridged cycles, closure -> {len(known)}; back to full pack: {back} new full-pack cycles'
            log(f'{N}: ' + s); summary.append(s)
        res = {}; rc = collections.Counter()
        for k, r, d in pool.imap_unordered(rw, list(allres), chunksize=2): res[k] = (allres[k], r, d); rc[r] += 1
        with open(B + f'new_{N}_bridge.txt', 'w') as f:
            f.write('# key pack n tricks reach deal  (pack bridge; verified by loop_of; not in the bank nor earlier new files)\n')
            for k, (t, r, d) in sorted(res.items()): f.write(f'{k[0]}/{k[1]} {P4} {N} {t} {r} {d}\n')
        if res:
            os.system(f'cp {B}new_{N}_bridge.txt {G}sizes/new_{N}_bridge.txt')
        line = f'{N} cards: {len(seeds)} deal cycles, {len(bypack)} bridge packs; NEW full-pack cycles {len(res)}, reach {dict(rc)}'
        log(line)
log('bridge done')

"""L4 check for the reachable skeletons with no deal in the deal files: rewind one cycle of the skeleton to equal
deals (process_skeleton.rewind), then test the transient condition on the deals found."""
import sys, glob, os, ast, collections, time
import multiprocessing as mp
sys.path.insert(0, '.'); sys.path.insert(0, './code/gpu_bmn')
import trans as T
import process_skeleton as ps
CALL = '/tmp/bmn_scratch/census/call'

def job(it):
    pack, n, sid, keys = it
    for key in keys[:3]:
        p, q = key.split('/'); st = ps.loop_of((p, q, 0))
        if not st: continue
        dl, comp = ps.rewind(st, n // 2, 60)
        for d in sorted(dl)[:50]:
            r = T.analyse(d[:n // 2] + '/' + d[n // 2:])
            if r and r[3] == 0: return pack, n, sid, 'ok', d, len(dl)
        if dl: return pack, n, sid, 'deals but none meets', '', len(dl)
    return pack, n, sid, 'no deal found', '', 0

need = [ast.literal_eval(l[7:].strip()) for l in open('trans_stats.txt') if l.startswith('NODEAL')]
want = collections.defaultdict(list); ns = {(p, n, s) for p, n, s in need}
for p, n, s in need: pass
for f in glob.glob(f'{CALL}/*_n*.tsv'):
    b = os.path.basename(f)
    if b.startswith('skel_'): continue
    pack, n = b[:-4].rsplit('_n', 1); n = int(n)
    for l in open(f):
        x = l.rstrip('\n').split('\t')
        if len(x) >= 7 and x[1] == 'yes' and (pack, n, x[6]) in ns and len(want[(pack, n, x[6])]) < 3:
            want[(pack, n, x[6])].append(x[0])
items = [(p, n, s, want[(p, n, s)]) for p, n, s in need]
c = collections.Counter(); t0 = time.time()
with mp.Pool(4) as pool, open('nodeal_result.tsv', 'w') as f:
    for pack, n, sid, res, d, nd in pool.imap_unordered(job, items):
        c[res] += 1; f.write(f'{pack}\t{n}\t{sid}\t{res}\t{d}\t{nd}\n')
print(dict(c), f'{time.time() - t0:.0f}s')

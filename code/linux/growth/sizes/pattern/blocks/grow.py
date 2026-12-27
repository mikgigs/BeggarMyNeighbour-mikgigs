"""Grow bank cycles at 50 by two blanks into 52 (ins2, C, 8 processes); loops -> cycle key -> bank at 52? -> pattern.
Usage: grow.py SAMPLE (0 = all). Output grow/: LOG.txt, new52.tsv (key, pattern, known pattern or NEW)."""
import sys, os, gzip, glob, random, subprocess, time, collections, io, contextlib
sys.path.insert(0, '/tmp/bmn_scratch')
sys.path.insert(0, './code/linux/growth')
with contextlib.redirect_stdout(io.StringIO()):
    from fill_new import ps
from multiprocessing import Pool
BIN = '/tmp/bmn_scratch/blocks/ins2'
O = '/tmp/bmn_scratch/blocks/grow/'; os.makedirs(O, exist_ok=True)
def log(s):
    s = time.strftime('%H:%M:%S ') + s; print(s, flush=True); open(O + 'LOG.txt', 'a').write(s + '\n')
def key(l):
    st = l.split('\t')[1]; pos, p = st.split(); a, b = pos.split('/'); s = ps.loop_of((a, b, int(p)))
    return '/'.join(min(((x, y) if q == 0 else (y, x)) for x, y, q in s)) if s else None
if __name__ == '__main__':
    N = int(sys.argv[1]); b50 = []; b52 = set()
    for f in sorted(glob.glob('./results/cycle_bank/bank_*.txt.gz')):
        for l in gzip.open(f, 'rt'):
            w = l.split()
            if len(w) > 4 and w[1] == 'AAAAJJJJKKKKQQQQ':
                if w[2] == '50': b50.append(w[0])
                elif w[2] == '52': b52.add(w[0])
    random.seed(4); src = b50 if N == 0 else random.sample(b50, N)
    log(f'{len(src)} cycles at 50 (of {len(b50)}); bank at 52: {len(b52)}; batches of 20,000'); t0 = time.time()
    done_f = O + 'done.txt'; done = int(open(done_f).read()) if os.path.exists(done_f) else 0
    newk = set(l.split('\t')[0] for l in open(O + 'new_keys.txt')) if os.path.exists(O + 'new_keys.txt') else set()
    fk = open(O + 'new_keys.txt', 'a')
    with Pool(8) as pool:
        for b0 in range(done, len(src), 20000):
            part = src[b0:b0 + 20000]
            P = [subprocess.Popen(['nice', '-n', '10', BIN], stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                                  stderr=subprocess.PIPE, text=True) for i in range(8)]
            import threading
            outs = [None] * 8
            def rd(i): outs[i] = P[i].stdout.read()
            th = [threading.Thread(target=rd, args=(i,)) for i in range(8)]
            for t in th: t.start()
            for i, p in enumerate(P): p.stdin.write(''.join(k + '\n' for k in part[i::8])); p.stdin.close()
            for t in th: t.join()
            for p in P: p.wait()
            ends = {}
            for o in outs:
                for l in o.splitlines(): ends.setdefault(l.split('\t')[1].strip(), l)
            K = set(k for k in pool.imap_unordered(key, list(ends.values()), chunksize=256) if k)
            nk = K - b52 - newk
            for k in sorted(nk): fk.write(k + '\n')
            fk.flush(); newk |= nk; open(done_f, 'w').write(str(b0 + len(part)))
            el = time.time() - t0; d = b0 + len(part) - done
            log(f'{b0 + len(part)}/{len(src)}: cycles at 52 this batch {len(K)}, new to the bank so far {len(newk)}, '
                f'ETA {el / d * (len(src) - b0 - len(part)) / 60:.0f} min')
    from engmut_class import one, known
    res = []
    for k in sorted(newk):
        y = one(f'52\t{k}\tx\n'); pat = y[2].replace('-', '') if y else '?'; res.append((k, pat, known(pat) or 'NEW'))
    open(O + 'new52.tsv', 'w').write(''.join('\t'.join(r) + '\n' for r in res))
    log(f'done: {len(res)} cycles new to the bank; patterns {collections.Counter(r[2] if r[2] == "NEW" else "known" for r in res)}; '
        f'NEW {sorted({r[1] for r in res if r[2] == "NEW"})[:10]}; {(time.time() - t0) / 60:.1f} min')

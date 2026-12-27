"""Engine mutation hunt for NEW PATTERNS. The pattern lives in the engine (front/engine split at the J- state).
One representative (front, engine) per distinct (size, engine court word) from modules/split.tsv; in the engine swap
every pair of courts of different rank; play front + mutated engine against J- (playlist, C, bigger hand leads).
Looping games -> canonical cycle -> skeleton -> court word -> match against the 134 known patterns (patterns_all.tsv,
'*' = free court). Output engmut/: LOG.txt, cycles.tsv (n key B, all distinct looping cycles), new_patterns.tsv."""
import collections, subprocess, sys, os, time, io, contextlib
sys.path.insert(0, './code/linux/growth')
with contextlib.redirect_stdout(io.StringIO()):
    from fill_new import ps
from multiprocessing import Pool
S = os.path.dirname(os.path.abspath(__file__)) + '/'; MODE = os.environ.get('MODE', 'ee'); O = S + ('engmut/' if MODE == 'ee' else f'engmut_{MODE}/'); os.makedirs(O, exist_ok=True)
R = './'
def log(*a):
    s = time.strftime('%H:%M:%S ') + ' '.join(map(str, a)); print(s, flush=True); open(O + 'LOG.txt', 'a').write(s + '\n')
PATS = [l.split('\t')[0] for l in open(R + 'code/linux/growth/sizes/pattern/complete/patterns_all.tsv') if l[0] != '#' and '\t' in l]
def known(w):
    for p in PATS:
        if len(p) == len(w) and all(a == '*' or a == b for a, b in zip(p, w)): return p
    return None
def jobs():
    rep = {}
    for l in open(S + 'modules/split.tsv'):
        n, r, f, e = l.rstrip('\n').split('\t'); k = (n, e.replace('-', ''))
        if k not in rep or (r == 'yes' and rep[k][0] != 'yes'): rep[k] = (r, f, e)
    return [v[1:] for v in rep.values()]
def work(chunk):
    lines = set()
    for f, e in chunk:
        if MODE == 'rp':
            import random; rnd = random.Random(hash((f, e)) & 0xffffffff); ix = [i for i, c in enumerate(e) if c != '-']
            cs = [e[i] for i in ix]
            for _ in range(50):
                rnd.shuffle(cs); m = list(e)
                for i, c in zip(ix, cs): m[i] = c
                lines.add(f + ''.join(m))
            continue
        x = f + e; L = len(f); ix = [i for i, c in enumerate(x) if c != '-']
        for a in range(len(ix)):
            for b in range(a + 1, len(ix)):
                i, j = ix[a], ix[b]
                if x[i] == x[j]: continue
                if MODE == 'ee' and i < L: continue
                if MODE == 'fe' and i >= L: continue
                m = list(x); m[i], m[j] = m[j], m[i]; lines.add(''.join(m))
    r = subprocess.run(['nice', '-n', '10', S + 'playlist'], input='\n'.join(lines) + '\n', capture_output=True, text=True)
    out = []
    for l in r.stdout.splitlines():
        B, st = l.split('\t'); pos, p = st.split(); a, b = pos.split('/'); s = ps.loop_of((a, b, int(p)))
        if s: out.append((len(B) + 2, '/'.join(min(((x, y) if q == 0 else (y, x)) for x, y, q in s)), B))
    return len(lines), out
if __name__ == '__main__':
    t0 = time.time(); J = jobs(); log(f'{len(J)} engines (one per size and engine court word); PATTERNS known {len(PATS)}')
    CH = [J[i::400] for i in range(400)]; games = 0; cyc = {}
    with Pool(8) as pool:
        for k, (g, out) in enumerate(pool.imap_unordered(work, CH)):
            games += g
            for n, key, B in out: cyc.setdefault((n, key), B)
            if (k + 1) % 10 == 0:
                el = time.time() - t0; log(f'part {k + 1}/400: games {games}, distinct cycles {len(cyc)}, ETA {el / (k + 1) * (400 - k - 1) / 60:.1f} min')
    with open(O + 'cycles.tsv', 'w') as f:
        for (n, key), B in sorted(cyc.items()): f.write(f'{n}\t{key}\t{B}\n')
    log(f'played {games}; {len(cyc)} distinct cycles; by size', dict(sorted(collections.Counter(n for n, k in cyc).items())))

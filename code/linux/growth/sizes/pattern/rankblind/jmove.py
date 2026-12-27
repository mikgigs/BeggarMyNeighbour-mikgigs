"""Jack moves on the rank-blind full-pack patterns (only J and * courts). Every skeleton of those patterns
(cenwin/skel_n*.tsv): one J token (J + its trailing blanks) removed and reinserted at every other token position of
either hand (leading blanks stay first); the 12 * filled with 3 random Q/K/A orders; the hand of the skeleton state
leads. Play (playpos, C); loops -> cycle -> skeleton -> pattern; known (patterns_all) or NEW.
Output jmove/: LOG.txt, new_patterns.tsv (pattern sizes example-skeleton example-key), cycles.tsv."""
import sys, os, glob, random, subprocess, collections, time, io, contextlib
from engmut_class import one, known
sys.path.insert(0, './code/linux/growth')
with contextlib.redirect_stdout(io.StringIO()):
    from fill_new import ps
from multiprocessing import Pool
O = 'jmove/'; os.makedirs(O, exist_ok=True)
def log(*a):
    s = time.strftime('%H:%M:%S ') + ' '.join(map(str, a)); print(s, flush=True); open(O + 'LOG.txt', 'a').write(s + '\n')
def toks(h):
    i = 0
    while i < len(h) and h[i] == '-': i += 1
    lead, out = h[:i], []
    while i < len(h):
        j = i + 1
        while j < len(h) and h[j] == '-': j += 1
        out.append(h[i:j]); i = j
    return lead, out
def variants(sk):
    a, b = sk.split('/'); (la, ta), (lb, tb) = toks(a), toks(b); H = [ta, tb]; out = set()
    for hs in (0, 1):
        for i, t in enumerate(H[hs]):
            if t[0] != 'J': continue
            rest = [list(H[0]), list(H[1])]; del rest[hs][i]
            for hd in (0, 1):
                for k in range(len(rest[hd]) + 1):
                    if hd == hs and k == i: continue
                    x = [list(rest[0]), list(rest[1])]; x[hd].insert(k, t)
                    A, B = la + ''.join(x[0]), lb + ''.join(x[1])
                    if A and B: out.add(A + '/' + B)
    return out
def fill(v, rnd):
    cs = list('AAAAKKKKQQQQ'); rnd.shuffle(cs); it = iter(cs)
    return ''.join(next(it) if c == '*' else c for c in v)
def play(lines):
    r = subprocess.run(['nice', '-n', '10', './playpos'], input=''.join(l + '\n' for l in lines), capture_output=True, text=True)
    out = []
    for l in r.stdout.splitlines():
        src, st = l.split('\t'); pos, p = st.split(); a, b = pos.split('/'); s = ps.loop_of((a, b, int(p)))
        if s: out.append((len(a) + len(b), '/'.join(min(((x, y) if q == 0 else (y, x)) for x, y, q in s)), src))
    return out
if __name__ == '__main__':
    t0 = time.time(); sks = set()
    for f in glob.glob('cenwin/skel_n*.tsv'):
        for l in open(f):
            x = l.rstrip('\n').split('\t')
            if len(x) >= 2 and set(x[1]) <= set('J*/'): sks.add(x[0])
    old = {s.replace('-', '') for s in sks}
    V = set()
    for s in sks: V |= variants(s)
    V -= sks; rnd = random.Random(7)
    lines = [fill(v, rnd) + ' 0' for v in sorted(V) for _ in range(3)]
    log(f'{len(sks)} skeletons of {len(old)} rank-blind patterns; {len(V)} Jack-moved skeletons; {len(lines)} games')
    ch = [lines[i::64] for i in range(64)]; cyc = {}
    with Pool(8) as pool:
        for k, out in enumerate(pool.imap_unordered(play, ch)):
            for n, key, src in out: cyc.setdefault((n, key), src)
            if (k + 1) % 8 == 0: log(f'part {k + 1}/64: distinct cycles {len(cyc)}')
    with open(O + 'cycles.tsv', 'w') as f:
        for (n, key), src in sorted(cyc.items()): f.write(f'{n}\t{key}\t{src}\n')
    log(f'{len(cyc)} distinct cycles; by size', dict(sorted(collections.Counter(n for n, k in cyc).items())))
    with Pool(8) as pool: res = [y for y in pool.imap_unordered(one, [f'{n}\t{k}\t{s}\n' for (n, k), s in cyc.items()], chunksize=32) if y]
    pats = collections.defaultdict(list)
    for n, k, s in res: pats[s.replace('-', '')].append((n, k, s))
    new = {p: v for p, v in pats.items() if not known(p)}
    log(f'{len(res)} classified; {len(pats)} patterns hit; known {len(pats) - len(new)}; NEW {len(new)}; {(time.time() - t0) / 60:.1f} min')
    with open(O + 'new_patterns.tsv', 'w') as f:
        for p, v in sorted(new.items(), key=lambda t: -len(t[1])):
            f.write(f'{p}\t{",".join(map(str, sorted({x[0] for x in v})))}\t{len(v)}\t{v[0][2]}\t{v[0][1]}\n')
            log(f'  NEW {p}  sizes {sorted({x[0] for x in v})}  cycles {len(v)}')

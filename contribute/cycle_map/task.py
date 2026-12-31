"""Tasks of the cycle map. No packages needed.
  python contribute/cycle_map/task.py                       draw a random task and show it
  python contribute/cycle_map/task.py --run                 draw a task and run it
  python contribute/cycle_map/task.py --run 36-P-S000       run this task (also to continue a stopped one)
  python contribute/cycle_map/task.py --pack raw.txt TASK   make the result file from D and C lines of another program
Options: --deck 36   --kind P|L|H   --threads 8   --list (what is open)
Volunteers ALWAYS search WITHOUT cuts (P, L and H, take what you like): a piece that finishes is proved and never has to be run again.
The kinds F and R use learned cuts or random orders and prove nothing; they are for the project itself and need --project.
Kinds:
  P  promising: pieces that hold known cycles or lie next to them, without cuts, up to 5,000 million positions each
  H  heavy: one subpiece of a heavy promising piece, without cuts, e.g. 46-H-S8450-bbcbbcbbcb; it runs on all cores
  F  fast look: a chunk of the deck with all learned cuts
  L  light pieces: a chunk of the deck without cuts, level 1, 2, 3 ... = up to 1, 4, 16 ... million positions a piece
  R  random round: 1,024 open pieces, branches in a random order, one of four sets of cuts"""
import subprocess, random, hashlib, argparse, time, threading, itertools
from state import *
STRONG = {'J0CUT': 1, 'JSEQ': 1, 'JRUN': 1, 'JCC': 1, 'CC2': 3}
MODES = [('strong', STRONG), ('J0CUT+JSEQ', {'J0CUT': 1, 'JSEQ': 1}), ('J0LEAD+JSEQ', {'J0LEAD': 1, 'JSEQ': 1}), ('none', {})]
WEIGHT = {'P': 60, 'L': 25, 'H': 15}                    # drawn at random: only searches without cuts
PCAP, PSIZE, RSIZE = 5 * 10 ** 9, 4, 1024
OUT = os.path.join(ROOT, 'contribute', 'output')
HDECKS = (42, 44, 46, 48)                       # H tasks drawn at random; the project's graphics card begins with 52 and 50

def groups(n):
    """the priority pieces of a deck in groups of 4 of one class, the most promising first: name -> (class, pieces)"""
    g, place = {}, {(c, q): i for i, (c, q, _, _) in enumerate(priority(n))}
    for cls in CLASSES:
        ps = [q for c, q, _, _ in priority(n) if c == cls]
        for i in range(0, len(ps), PSIZE): g['%d-P-%s%03d' % (n, cls, i // PSIZE)] = (cls, ps[i:i + PSIZE])
    return dict(sorted(g.items(), key=lambda t: min(place[t[1][0], q] for q in t[1][1])))

def define(task, st, heavy=False):
    """task name -> (class, pieces, cuts name, settings, cap, seed)"""
    n, kind, rest = task.split('-', 2)
    if kind == 'P':
        cls, ps = groups(int(n))[task]; z = sizes(int(n))          # pieces known to be heavier than the cap are left to the GPU
        return cls, [q for q in ps if not st.proved[cls][q] and (heavy or z.get((cls, q), 0) <= PCAP)], 'none', {}, PCAP, 0
    if kind == 'F':
        cls, k = rest[0], int(rest[1:]); return cls, list(chunk_pieces(int(n), cls, k)), 'strong', STRONG, 20 * 10 ** 6, 0
    if kind[0] == 'L':
        cls, k, lv = rest[0], int(rest[1:]), int(kind[1:])
        return cls, [q for q in chunk_pieces(int(n), cls, k) if not st.proved[cls][q]], 'none', {}, 10 ** 6 * 4 ** (lv - 1), 0
    if kind == 'R':
        seed = int(rest); r = random.Random(seed); cls = r.choices('SMB', (2, 5, 3))[0]
        mode, env = MODES[r.randrange(4)]; m = count(int(n), cls)
        ps = sorted(set(r.sample(range(m), min(RSIZE, m)))); return cls, [q for q in ps if not st.proved[cls][q]], mode, env, 10 ** 7, seed
    raise SystemExit('unknown task ' + task)

def open_tasks(n, kind, st):
    if kind == 'P': z = sizes(n); return [t for t, (c, ps) in groups(n).items() if any(not st.proved[c][q] and st.tried.get((c, q), 0) < PCAP and z.get((c, q), 0) <= PCAP for q in ps)]
    if kind == 'H': return ['%d-H-%s%d-%s' % (n, c, q, w) for _, c, q, w, _ in subpieces(n) if not st.proved[c][q] and w not in st.subs.get((c, q), {})]
    if kind == 'R': return ['%d-R-%d' % (n, random.randrange(1, 10 ** 9))]
    names = lambda k: ['%d-%s-%s%04d' % (n, k, c, i) for c in CLASSES for i in range(chunks(n, c))]
    if kind == 'F': return [t for t in names('F') if t not in st.files]
    for lv in range(1, 12):
        o = [t for t in names('L%d' % lv) if t not in st.files]
        if o: return o
    return []

def program():
    src = os.path.join(ROOT, 'code', 'linux', 'census_lazy', 'balanced', 'lcbal.c'); exe = os.path.join(OUT, 'lcbal.exe' if os.name == 'nt' else 'lcbal'); os.makedirs(OUT, exist_ok=True)
    if not os.path.exists(exe) or os.path.getmtime(exe) < os.path.getmtime(src):
        print('building the program ...'); subprocess.run(['gcc', '-O3', '-march=native', '-fopenmp', '-w', '-o', exe, src, '-lm'], check=True)
    return exe

def pack(task, cls, ps, cuts, cap, seed, raw, dst):
    """raw output -> the result file; False if pieces are missing"""
    D, C = {}, set()
    for l in open(raw):
        w = l.split()
        if len(w) >= 6 and w[0] == 'D' and l.endswith('\n'): D[int(w[1])] = w
        elif len(w) == 3 and w[0] == 'C' and len(w[2]) == int(task.split('-')[0]) + 1: C.add((int(w[1]), w[2]))
    miss = [q for q in ps if q not in D]
    if miss: print('%d of %d pieces are not done yet; run the task again to continue' % (len(miss), len(ps))); return False
    n, kind, rest = task.split('-', 2); sweep = kind[0] in 'FL'
    h = hashlib.sha256(''.join('%d %s\n' % (q, D[q][3]) for q in sorted(ps)).encode()).hexdigest()[:16]
    with gzip.open(dst, 'wt') as f:
        f.write('# task %s\n# class %s\n# cuts %s\n# cap %d\n# seed %d\n# pieces %d\n# positions %d\n# check %s\n' % (task, cls, cuts, cap, seed, len(ps), sum(int(D[q][3]) for q in ps), h))
        if sweep:
            k = int(rest[1:]); s = set(ps); f.write('F %s %d %d %s\n' % (cls, k, chunks(int(n), cls), pack_bits([q in s and D[q][-1] != 'T' for q in chunk_pieces(int(n), cls, k)])))
        for q in sorted(ps):
            if not sweep or D[q][4] != '0': f.write(' '.join(D[q]) + '\n')
        for q, c in sorted(C): f.write('C %d %s\n' % (q, c))
    fin = sum(D[q][-1] != 'T' for q in ps); known = {(c, q): k for c, q, _, k in priority(int(n))}; got = {}
    for q, c in C: got[q] = got.get(q, 0) + 1
    print('%s: %d of %d pieces finished%s, %d cycles' % (task, fin, len(ps), ' and proved' if cuts == 'none' else '', len(C)))
    for q, k in sorted(got.items()):
        if k > known.get((cls, q), 0): print('  *** piece %s%d: %d cycles, %d were known: POSSIBLY NEW CYCLES ***' % (cls, q, k, known.get((cls, q), 0)))
    print('Send this file in a pull request, into results/cycle_map/%s/ :\n  %s' % (n, dst)); return True

def heavy(task, threads, run):
    """one subpiece, cut again into up to 128 parts, one core each; finished parts are kept"""
    n, _, p, word = task.split('-'); n = int(n); cls, q = p[0], int(p[1:]); hit = [r for r in subpieces(n) if r[1:4] == (cls, q, word)]
    if cls not in CLASSES or not 1 <= len(word) <= 20 or set(word) - set('bc') or not 0 <= q < count(n, cls): raise SystemExit('unknown task ' + task)
    a, k = next((a, k) for (x, y, a), (b, k, c1, h0, h1) in table(n, cls)[0].items() if b <= q < b + (1 << k if a > 0 else 1) * c1)
    if k != SPLITK or a - k < len(word): raise SystemExit('this piece has no such subpiece')
    est, known = (hit[0][0], hit[0][4]) if hit else (0, None); m = min(7, a - k - len(word)); parts = [''.join(x) or '.' for x in itertools.product('bc', repeat=m)]
    print('Task %s: one subpiece of a heavy piece, %d cards, without cuts, about %s positions, %d parts, %s' % (task, n, format(int(est), ',') if est else 'unknown', len(parts), 'not on the list' if known is None else '%d known cycles' % known))
    if not run: print('Run it with:  python contribute/cycle_map/task.py --run %s' % task); return
    exe = program(); raw = os.path.join(OUT, task + '.raw'); D, C = {}, set()
    def take(ls):
        for l in ls:
            w = l.split()
            if len(w) == 5 and w[0] == 'P' and l.endswith('\n'): D[w[1]] = (int(w[2]), int(w[3]), float(w[4]))
            elif len(w) == 2 and w[0] == 'C' and len(w[1]) == n + 1: C.add(w[1])
    if os.path.exists(raw): take(open(raw))
    todo = iter([x for x in parts if x not in D]); lock = threading.Lock(); t0 = time.time(); new, bad = [], []; lo, hi = CLASSES[cls]
    env = {k: v for k, v in os.environ.items() if k not in ('J0CUT', 'J0LEAD', 'JSEQ', 'JRUN', 'JCC', 'CC2', 'JALL', 'SPLIT', 'ITEMS', 'DIP', 'SEED', 'RETRY', 'RESUME', 'PIECES', 'USTEP', 'UOFF', 'BUDGET', 'PATTERNS', 'PREFIX', 'PRE3', 'TAILJ', 'GRAM', 'SKEL', 'FOLLOW', 'COURTS')}
    env.update(M0MIN=str(lo), M0MAX=str(hi), SPLITK=str(SPLITK), NOWEIGHT='1', RANKS='1', UFIRST=str(q), ULAST=str(q), OMP_NUM_THREADS='1')
    def worker():
        while True:
            with lock: x = next(todo, None)
            if x is None: return
            r = subprocess.run([exe, str(n)], env=dict(env, SUB=word + x.strip('.')), capture_output=True, text=True); L = [l.split() for l in r.stdout.splitlines()]
            d = [w for w in L if len(w) >= 6 and w[:2] == ['D', str(q)]]; c = sorted({w[2] for w in L if len(w) == 3 and w[:2] == ['C', str(q)]})
            with lock:
                if r.returncode or 'SUB ' + word + x.strip('.') not in r.stderr or len(d) != 1 or d[0][-1] == 'T' or int(d[0][4]) != len(c): bad.append(x); print('PROBLEM: no result for part', x, flush=True); continue
                out = ['C %s\n' % y for y in c] + ['P %s %s %s %s\n' % (x, d[0][3], d[0][4], d[0][5])]
                with open(raw, 'a') as f: f.writelines(out)                                          # C before P: a part counts only with its P line
                take(out); new.append(int(d[0][3])); pos = sum(v[0] for v in D.values())
                print('part %d of %d, %s positions%s, %d cycles, %.1f million a second' % (len(D), len(parts), format(pos, ','), ' (%.0f %%)' % (100 * pos / est) if est else '', len(C), sum(new) / 1e6 / max(time.time() - t0, 1e-3)), flush=True)
    ts = [threading.Thread(target=worker, daemon=True) for _ in range(threads)]; [t.start() for t in ts]
    try:
        while any(t.is_alive() for t in ts): time.sleep(.2)
    except KeyboardInterrupt: raise SystemExit('stopped: %d of %d parts are kept; run the task again to continue' % (len(D), len(parts)))
    if bad or len(D) < len(parts): print('%d of %d parts are done; run the task again to continue' % (len(D), len(parts))); return
    pos = sum(v[0] for v in D.values()); dst = os.path.join(OUT, task + '.txt.gz'); h = hashlib.sha256(''.join('%s %d\n' % (x, v[0]) for x, v in sorted(D.items())).encode()).hexdigest()[:16]
    with gzip.open(dst, 'wt') as f:
        f.write('# task %s\n# class %s\n# cuts none\n# positions %d\n# check %s\n' % (task, cls, pos, h)); f.writelines('C %s %d %s %s\n' % (cls, q, word, y) for y in sorted(C))
        f.write('D %s %d %s %d %d %.1f\n' % (cls, q, word, pos, len(C), sum(v[2] for v in D.values())))
    print('%s: finished and proved, %s positions, %d cycles%s' % (task, format(pos, ','), len(C), '' if known is None else ' (known %d)' % known))
    if known is not None and len(C) > known: print('  *** POSSIBLY NEW CYCLES ***')
    if known is not None and len(C) < known: print('  *** KNOWN CYCLES MISSING: please report this ***')
    print('Send this file in a pull request, into results/cycle_map/%d/ :\n  %s' % (n, dst))

def main():
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument('task', nargs='?'); a.add_argument('--run', action='store_true'); a.add_argument('--deck', type=int, choices=[n for n in DECKS if n not in ON_HOLD])
    a.add_argument('--pack'); a.add_argument('--kind', choices='PFLRH'); a.add_argument('--threads', type=int, default=os.cpu_count()); a.add_argument('--list', action='store_true'); a.add_argument('--project', action='store_true', help='allow the kinds F and R (not for volunteers)'); o = a.parse_args()
    if o.list:
        for n in DECKS:
            if n in ON_HOLD: print(n, 'on hold'); continue
            st = State(n); print(n, '  '.join('%s: %d open' % (k, len(open_tasks(n, k, st))) for k in 'PLHF'), ' R: always'); 
        return
    if o.task: task = o.task; st = State(int(task.split('-')[0]))
    else:
        n = o.deck or random.choice([n for n in DECKS if n not in ON_HOLD]); st = State(n); ts = []
        while not ts:
            kd = o.kind or random.choices(list(WEIGHT), WEIGHT.values())[0]
            if kd == 'H' and not o.deck and n not in HDECKS: n = random.choice(HDECKS); st = State(n)
            ts = open_tasks(n, kd, st)
            if not ts and kd == 'H' and o.kind and o.deck: raise SystemExit('no heavy subpieces are open in this deck')
        task = ts[int(len(ts) * random.random() ** (3 if ts[0].split('-')[1] in 'PH' else 1))]     # promising: mostly from the top of the list
    if int(task.split('-')[0]) in ON_HOLD: raise SystemExit('this deck is on hold')
    if o.run and task.split('-')[1] in 'FR' and not o.project: raise SystemExit('F and R are not for volunteers: please take a P or an L task (searches without cuts)')
    if task.split('-')[1] == 'H': return heavy(task, o.threads, o.run)
    cls, ps, cuts, env, cap, seed = define(task, st, heavy=bool(o.pack))
    print('Task %s: %s cards, class %s, %d pieces, cuts: %s, up to %s positions a piece' % (task, task.split('-')[0], cls, len(ps), cuts, format(cap, ',')))
    if o.pack: os.makedirs(OUT, exist_ok=True); pack(task, cls, ps, cuts, cap, seed, o.pack, os.path.join(OUT, task + '.txt.gz')); return
    if not o.run: print('Run it with:  python contribute/cycle_map/task.py --run %s' % task); return
    if not ps: print('nothing left to do in this task'); return
    exe = program(); base = os.path.join(OUT, task); raw = base + '.raw'
    with open(base + '.pieces', 'w') as f: f.write('\n'.join(map(str, ps)) + '\n')
    e = dict(os.environ); [e.pop(k, None) for k in ('J0CUT', 'J0LEAD', 'JSEQ', 'JRUN', 'JCC', 'CC2', 'RANKS', 'SPLIT', 'ITEMS', 'DIP', 'UFIRST', 'ULAST', 'USTEP', 'UOFF', 'RETRY')]
    lo, hi = CLASSES[cls]; e.update({k: str(v) for k, v in dict(env, RANKS=2 if task.split('-')[1][0] == 'L' else 1, M0MIN=lo, M0MAX=hi, SPLITK=SPLITK, NOWEIGHT=1, BUDGET=cap, SEED=seed, PIECES=base + '.pieces', OMP_NUM_THREADS=o.threads).items()})
    if os.path.exists(raw): e['RESUME'] = raw
    t = time.time()
    with open(raw, 'a') as f, open(base + '.log', 'w') as g: subprocess.run([exe, task.split('-')[0]], env=e, stdout=f, stderr=g)
    print('%.0f seconds' % (time.time() - t)); pack(task, cls, ps, cuts, cap, seed, raw, base + '.txt.gz')
if __name__ == '__main__': main()

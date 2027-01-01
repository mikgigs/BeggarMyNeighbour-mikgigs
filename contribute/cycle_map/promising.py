"""Runs all promising pieces of all decks WITHOUT cuts on the processor, the lightest first. A piece above 2e9 estimated positions is cut into up to
1,024 parts, so that all threads work on it. Stop it any time (Ctrl+C) and start it again: finished pieces and parts are kept.
Pieces estimated above --largest (default: the cap) are left out; a piece that passes the cap is stopped and proves nothing.
Usage: python contribute/cycle_map/promising.py [--threads 8] [--cap 15000000000] [--largest 15000000000] [--deck 36] [--max 50] [--piece M273125] [--pack]
Raw results: contribute/output/promising/DECK_CLASS.raw (D and C lines), parts of unfinished pieces: DECK_CLASS.parts. --pack: only make the result files of the P tasks that are complete."""
import argparse, itertools, os, subprocess, threading, time
from state import *
import task as T
DIR = os.path.join(T.OUT, 'promising')

def done(n, c, cap):
    f = os.path.join(DIR, '%d_%s.raw' % (n, c)); r = {}
    if os.path.exists(f):
        for l in open(f):
            w = l.split()
            if w and w[0] == 'D' and len(w) >= 6 and (w[-1] != 'T' or int(w[3]) >= cap): r[int(w[1])] = w
    return r

def cut(n, c, q, e, size=1e9):
    """the parts of one piece: words of b (blank) and c (court) for the next places of the first hand; [''] = the whole piece"""
    a, k = next((a, k) for (x, y, a), (b, k, c1, h0, h1) in table(n, c)[0].items() if b <= q < b + (1 << k if a > 0 else 1) * c1); m = 0
    while e > 2e9 and k == SPLITK and m < min(10, a - k) and e / 2 ** m > size: m += 1
    return [''.join(x) for x in itertools.product('bc', repeat=m)]

def parts(n, c):
    """finished parts: {(piece, word): (positions, cycles, seconds, [C lines])}"""
    f = os.path.join(DIR, '%d_%s.parts' % (n, c)); r, C = {}, {}
    if os.path.exists(f):
        for l in open(f):
            w = l.split()
            if not l.endswith('\n'): continue
            if len(w) == 4 and w[0] == 'C' and len(w[3]) == n + 1: C.setdefault((int(w[1]), w[2]), set()).add(w[3])
            elif len(w) == 6 and w[0] == 'P' and len(C.get((int(w[1]), w[2]), ())) == int(w[4]): r[int(w[1]), w[2]] = (int(w[3]), int(w[4]), float(w[5]), C.get((int(w[1]), w[2]), set()))
    return r

def only(n, c, ps, t):
    """the result file of one P task: only the lines of its own pieces"""
    f = os.path.join(DIR, 'one.raw'); w = {str(q) for q in ps}
    with open(f, 'w') as g: g.writelines(l for l in open(os.path.join(DIR, '%d_%s.raw' % (n, c))) if l.split()[1:2] and l.split()[1] in w)
    subprocess.run([os.sys.executable, os.path.join(HERE, 'task.py'), '--pack', f, t]); os.remove(f)

def main():
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); a.add_argument('--threads', type=int, default=8); a.add_argument('--cap', type=int, default=15 * 10 ** 9); a.add_argument('--largest', type=float, help='leave out pieces estimated above this')
    a.add_argument('--deck', type=int); a.add_argument('--max', type=int, default=10 ** 9); a.add_argument('--piece', help='only this one, e.g. M273125'); a.add_argument('--pack', action='store_true'); o = a.parse_args(); os.makedirs(DIR, exist_ok=True)
    decks = [o.deck] if o.deck else DECKS
    if o.pack:
        for n in decks:
            d = {c: done(n, c, o.cap) for c in CLASSES}; st = State(n)
            for t, (c, ps) in T.groups(n).items():
                if t not in st.files and all(q in d[c] or st.proved[c][q] for q in ps) and any(q in d[c] and not st.proved[c][q] for q in ps): only(n, c, ps, t)      # only with something new
        return
    known = {(n, c, q): k for n in decks for c, q, w, k in priority(n)}; z = {n: sizes(n) for n in decks}; have = {(n, c): done(n, c, o.cap) for n in decks for c in CLASSES}
    st = {n: State(n) for n in decks}                                # pieces already proved in results/cycle_map/ are skipped
    todo = sorted((z[n].get((c, q), 1e18), n, c, q) for n, c, q in known if q not in have[n, c] and not st[n].proved[c][q] and o.piece in (None, c + str(q)))
    big = [x for x in todo if x[0] > (o.largest or o.cap)] if not o.piece else []; todo = [x for x in todo if x not in big][:o.max]
    old = {(n, c): parts(n, c) for n, c in {(n, c) for _, n, c, _ in todo}}; J, jobs = {}, []
    for e, n, c, q in todo:
        W = cut(n, c, q, e); P = {x: old[n, c][q, x] for x in W if (q, x) in old[n, c]}; J[n, c, q] = dict(e=e, words=W, got=P, end=False)
        jobs += [(n, c, q, x) for x in W if x not in P] or [(n, c, q, None)]                                     # None: all parts are there, only the sum is missing
    work = sum(min(j['e'], o.cap) * (1 - len(j['got']) / len(j['words'])) for j in J.values())
    print('%d pieces to do in %d runs, about %.2e positions, %d threads; %d larger pieces left out' % (len(todo), len(jobs), work, o.threads, len(big)), flush=True)
    exe = T.program(); lock = threading.Lock(); s = dict(pos=0, work=0., n=0, fin=0, err=0, run=0); t0 = time.time(); it = iter(jobs); told = [t0]
    def close(n, c, q, stop):
        """writes the D line of a piece (C before D: a piece counts only with its D line)"""
        j = J[n, c, q]; j['end'] = True; g = j['got'].values(); pos = sum(v[0] for v in g); C = sorted(set().union(*(v[3] for v in g))); cy = len(C); k = known[n, c, q]
        with open(os.path.join(DIR, '%d_%s.raw' % (n, c)), 'a') as f: f.writelines(['C %d %s\n' % (q, x) for x in C] + ['D %d %s %d %d %.1f%s\n' % (q, j.get('w2', '0'), pos, cy, sum(v[2] for v in g), ' T' if stop else '')])
        s['n'] += 1; s['fin'] += not stop; note = '  MORE CYCLES THAN KNOWN' if cy > k else '  KNOWN CYCLES MISSING' if not stop and cy < k else ''
        print('%d of %d  %d cards %s%d: %s positions (estimate %.1e), %d cycles (known %d)%s%s | finished %d%s' % (s['n'], len(todo), n, c, q, format(pos, ','), j['e'], cy, k, '  stopped' if stop else '', note, s['fin'], rate()), flush=True)
    def rate():
        t = time.time() - t0; return ', %.1f million a second, about %.1f hours left' % (s['pos'] / t / 1e6, max(work - s['work'], 0) * t / max(s['work'], 1) / 3600)
    def worker():
        while True:
            with lock: j = next(it, None)
            if j is None: return
            n, c, q, x = j; g = J[n, c, q]; lo, hi = CLASSES[c]; share = min(g['e'], o.cap) / len(g['words'])
            if x is None:
                with lock: close(n, c, q, False)
                continue
            if g['end']: s['work'] += share; continue
            env = {k: v for k, v in os.environ.items() if k not in ('J0CUT', 'J0LEAD', 'JSEQ', 'JRUN', 'JCC', 'CC2', 'JALL', 'SPLIT', 'ITEMS', 'DIP', 'SEED', 'RETRY', 'RESUME', 'PIECES', 'USTEP', 'UOFF', 'SUB', 'PATTERNS', 'PREFIX', 'PRE3', 'TAILJ', 'GRAM', 'SKEL', 'FOLLOW', 'COURTS')}
            env.update(M0MIN=str(lo), M0MAX=str(hi), SPLITK=str(SPLITK), NOWEIGHT='1', RANKS='1', BUDGET=str(o.cap), UFIRST=str(q), ULAST=str(q), OMP_NUM_THREADS='1'); env.update({'SUB': x} if x else {})
            r = subprocess.run([exe, str(n)], env=env, capture_output=True, text=True); L = [l.split() for l in r.stdout.splitlines()]
            D = [w for w in L if len(w) >= 6 and w[:2] == ['D', str(q)]]; C = {w[2] for w in L if len(w) == 3 and w[:2] == ['C', str(q)]}
            with lock:
                s['work'] += share
                if g['end']: continue
                if r.returncode or len(D) != 1 or (x and 'SUB ' + x not in r.stderr) or int(D[0][4]) != len(C): s['err'] += 1; print('PROBLEM: no result for', n, c, q, x, flush=True); continue
                w = D[0]; g['w2'] = w[2]; s['pos'] += int(w[3]); g['got'][x] = (int(w[3]), int(w[4]), float(w[5]), C); stop = w[-1] == 'T'
                if x and not stop:
                    with open(os.path.join(DIR, '%d_%s.parts' % (n, c)), 'a') as f: f.writelines(['C %d %s %s\n' % (q, x, y) for y in sorted(C)] + ['P %d %s %s %s %s\n' % (q, x, w[3], w[4], w[5])])
                if stop or sum(v[0] for v in g['got'].values()) >= o.cap and len(g['got']) < len(g['words']): close(n, c, q, True)
                elif len(g['got']) == len(g['words']): close(n, c, q, False)
                elif time.time() - told[0] > 60: told[0] = time.time(); print('   %d cards %s%d: part %d of %d, %d cycles so far%s' % (n, c, q, len(g['got']), len(g['words']), len(set().union(*(v[3] for v in g['got'].values()))), rate()), flush=True)
    ts = [threading.Thread(target=worker, daemon=True) for _ in range(o.threads)]; [t.start() for t in ts]
    while any(t.is_alive() for t in ts): time.sleep(.5)
    print('done: %d pieces, %d finished, %d problems. Now: python contribute/cycle_map/promising.py --pack' % (s['n'], s['fin'], s['err']))
if __name__ == '__main__': main()

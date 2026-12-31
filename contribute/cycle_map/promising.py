"""Runs all promising pieces of all decks WITHOUT cuts on the processor, the lightest first, one piece per thread. Stop it any time (Ctrl+C) and start it again:
finished pieces are kept; only the pieces that were running start again.
Usage: python contribute/cycle_map/promising.py [--threads 8] [--cap 15000000000] [--deck 36] [--max 50] [--piece M273125] [--pack]
Raw results: contribute/output/promising/DECK_CLASS.raw (D and C lines). --pack: only make the result files of the P tasks that are complete."""
import argparse, os, subprocess, threading, time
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

def only(n, c, ps, t):
    """the result file of one P task: only the lines of its own pieces"""
    f = os.path.join(DIR, 'one.raw'); w = {str(q) for q in ps}
    with open(f, 'w') as g: g.writelines(l for l in open(os.path.join(DIR, '%d_%s.raw' % (n, c))) if l.split()[1:2] and l.split()[1] in w)
    subprocess.run([os.sys.executable, os.path.join(HERE, 'task.py'), '--pack', f, t]); os.remove(f)

def main():
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); a.add_argument('--threads', type=int, default=8); a.add_argument('--cap', type=int, default=15 * 10 ** 9)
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
    todo = sorted((z[n].get((c, q), 1e18), n, c, q) for n, c, q in known if q not in have[n, c] and not st[n].proved[c][q] and o.piece in (None, c + str(q)))[:o.max]
    work = sum(min(e, o.cap) for e, *_ in todo); print('%d pieces to do, at most %.2e positions, %d threads' % (len(todo), work, o.threads), flush=True)
    exe = T.program(); lock = threading.Lock(); s = dict(pos=0, n=0, fin=0, err=0); t0 = time.time(); it = iter(todo)
    def worker():
        while True:
            with lock: j = next(it, None)
            if j is None: return
            e, n, c, q = j; lo, hi = CLASSES[c]; env = {k: v for k, v in os.environ.items() if k not in ('J0CUT', 'J0LEAD', 'JSEQ', 'JRUN', 'JCC', 'CC2', 'JALL', 'SPLIT', 'ITEMS', 'DIP', 'SEED', 'RETRY', 'RESUME', 'PIECES', 'USTEP', 'UOFF')}
            env.update(M0MIN=str(lo), M0MAX=str(hi), SPLITK=str(SPLITK), NOWEIGHT='1', RANKS='1', BUDGET=str(o.cap), UFIRST=str(q), ULAST=str(q), OMP_NUM_THREADS='1')
            r = subprocess.run([exe, str(n)], env=env, capture_output=True, text=True).stdout.splitlines()
            L = [l for l in r if l.split()[:2] in (['D', str(q)], ['C', str(q)])]; D = [l.split() for l in L if l[0] == 'D']
            with lock:
                if len(D) != 1: s['err'] += 1; print('PROBLEM: no result for', n, c, q, flush=True); continue
                with open(os.path.join(DIR, '%d_%s.raw' % (n, c)), 'a') as f: f.write('\n'.join(sorted(L)) + '\n')            # C before D: a piece counts only with its D line
                w = D[0]; s['pos'] += int(w[3]); s['n'] += 1; s['fin'] += w[-1] != 'T'; v = s['pos'] / (time.time() - t0); cy = int(w[4]); k = known[n, c, q]
                note = '  MORE CYCLES THAN KNOWN' if cy > k else '  KNOWN CYCLES MISSING' if w[-1] != 'T' and cy < k else ''
                print('%d of %d  %d cards %s%d: %s positions (estimate %.1e), %d cycles (known %d)%s%s | finished %d, %.1f million a second, about %.1f hours left' % (s['n'], len(todo), n, c, q, format(int(w[3]), ','), e, cy, k, '  stopped' if w[-1] == 'T' else '', note, s['fin'], v / 1e6, max(work - s['pos'], 0) / max(v, 1) / 3600), flush=True)
    ts = [threading.Thread(target=worker, daemon=True) for _ in range(o.threads)]; [t.start() for t in ts]
    while any(t.is_alive() for t in ts): time.sleep(.5)
    print('done: %d pieces, %d finished, %d problems. Now: python contribute/cycle_map/promising.py --pack' % (s['n'], s['fin'], s['err']))
if __name__ == '__main__': main()

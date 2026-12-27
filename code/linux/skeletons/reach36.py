"""Reach of the 36-card closure cycles that are missing from the bank or 'unknown' there.
Backward play stops at the first equal deal (reach yes); complete without one -> no; cap -> cut.
The deal is replayed and must enter the same cycle. Resumable; output reach36_done.txt: key tricks reach deal tag."""
import sys, os, time, gzip
import multiprocessing as mp
sys.path.insert(0, './code/gpu_bmn')
import process_skeleton as ps

HALF = 18


def key_of(st):
    return min(((a, b) if p == 0 else (b, a)) for a, b, p in st)


def first_deal(st, cap=300000):
    frontier = set(st); seen = set(frontier)
    for a, b, p in seen:
        if len(a) == HALF:
            return (a + b if p == 0 else b + a), True
    while frontier and len(seen) < cap:
        nxt = set()
        for s in frontier:
            for x in ps.predecessors(s):
                if x not in seen:
                    seen.add(x); nxt.add(x)
                    if len(x[0]) == HALF:
                        return (x[0] + x[1] if x[2] == 0 else x[1] + x[0]), True
        frontier = nxt
    return None, not frontier


def work(item):
    key, T = item
    p, q = key.split('/')
    st = ps.loop_of((p, q, 0))
    d, complete = first_deal(st)
    if d:
        st2 = ps.loop_of((d[:HALF], d[HALF:], 0))
        assert st2 and key_of(st2) == key_of(st), 'deal does not enter the cycle'
        return key, T, 'yes', d
    return key, T, ('no' if complete else 'cut'), '-'


def main():
    items = []
    for f, col in (('check_c4_n36_missing.txt', 1), ('check_c4_n36_found.txt', 1)):
        for l in open(f):
            if l.startswith('#'):
                continue
            x = l.split()
            if f.endswith('found.txt') and x[-1] != 'unknown':
                continue
            items.append((x[0], x[1]))
    done = set()
    if os.path.exists('reach36_done.txt'):
        done = {l.split()[0] for l in open('reach36_done.txt')}
    todo = [it for it in items if it[0] not in done]
    known = set()
    for l in gzip.open('./results/decks/c4_n36.txt.gz', 'rt'):
        if not l.startswith('#'):
            x = l.split()
            if len(x) > 3: known.add(x[3].replace('/', ''))
    pats = set()
    for l in open('./results/INFINITE_PATTERNS_JACK_ONLY.txt'):
        x = l.split()
        if len(x) >= 4 and x[0] == '4' and x[1] == '36': pats.add(x[3].replace('/', ''))
    out = open('reach36_done.txt', 'a'); log = open('reach36.log', 'a')
    log.write(f'{time.ctime()}: {len(items)} cycles, {len(todo)} to do\n'); log.flush()
    t0 = time.time(); k = 0; cnt = {}
    with mp.Pool(int(sys.argv[1])) as pool:
        for key, T, reach, d in pool.imap_unordered(work, todo, chunksize=8):
            k += 1
            tag = '-'
            if d != '-':
                h = ''.join('H' if c in 'QKA' else c for c in d)
                tag = 'known' if d in known else ('pattern' if h in pats else 'NEW')
            cnt[reach + '/' + tag] = cnt.get(reach + '/' + tag, 0) + 1
            out.write(f'{key} {T} {reach} {d if d == "-" else d[:HALF] + "/" + d[HALF:]} {tag}\n')
            if k % 500 == 0 or k == len(todo):
                out.flush(); el = time.time() - t0
                log.write(f'{time.strftime("%H:%M:%S")} {k}/{len(todo)} {cnt} {el:.0f}s ETA {el / k * (len(todo) - k) / 60:.0f} min\n'); log.flush()
    log.write('finished\n')


if __name__ == '__main__':
    main()

"""Complete rewind of bank cycles with reach 'unknown' (one pack and size), parallel, resumable.
Usage: rewind_bank.py POSITIONS(key tricks) N WORKERS
Outputs (cwd): rb_done.txt (key complete ndeals), rb_hits.txt (key deal) written at once, rb_progress.log.
"""
import sys, os, time
import multiprocessing as mp
sys.path.insert(0, './code/gpu_bmn')
import process_skeleton as ps


def work(key):
    p, q = key.split('/')
    st = ps.loop_of((p, q, 0))
    if not st:
        return key, 'NOLOOP', []
    dl, comp = ps.rewind(st, HALF, 120)
    return key, 'complete' if comp else 'cut', sorted(dl)


def main():
    global HALF
    path, n, workers = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
    HALF = n // 2
    keys = [l.split()[0] for l in open(path) if l.strip() and not l.startswith('#')]
    done = set()
    if os.path.exists('rb_done.txt'):
        done = {l.split()[0] for l in open('rb_done.txt')}
    todo = [k for k in keys if k not in done]
    known = set(l.strip().replace('/', '') for l in open('./results/standard_pack/deals_52_all.txt') if '/' in l)
    fd, fh, fl = open('rb_done.txt', 'a'), open('rb_hits.txt', 'a'), open('rb_progress.log', 'a')
    t0 = time.time(); k = reach = cut = new = 0
    fl.write(f'start {time.ctime()}: {len(keys)} cycles, {len(done)} already done, {len(todo)} to do, {workers} workers\n'); fl.flush()
    with mp.Pool(workers, initializer=_init, initargs=(HALF,)) as pool:
        for key, status, deals in pool.imap_unordered(work, todo, chunksize=64):
            k += 1
            cut += status != 'complete'
            if deals:
                reach += 1
                for d in deals:
                    tag = 'known' if d in known else 'NEW'
                    new += tag == 'NEW'
                    fh.write(f'{key} {d[:HALF]}/{d[HALF:]} {tag}\n')
                fh.flush()
            fd.write(f'{key} {status} {len(deals)}\n')
            if k % 5000 == 0 or k == len(todo):
                fd.flush()
                el = time.time() - t0
                fl.write(f'{time.strftime("%H:%M:%S")} {k}/{len(todo)} done, reachable {reach}, NEW deals {new}, '
                         f'incomplete {cut}, {el:.0f}s, ETA {el / k * (len(todo) - k) / 60:.0f} min\n')
                fl.flush()
    fl.write(f'finished {time.ctime()}\n')


def _init(h):
    global HALF
    HALF = h


if __name__ == '__main__':
    main()

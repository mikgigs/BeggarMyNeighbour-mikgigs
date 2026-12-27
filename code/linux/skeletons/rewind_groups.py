"""Complete rewind of every bank cycle with reach 'unknown', even sizes <= 52, biggest group first.
Usage: rewind_groups.py WORKERS [SKIP pack:n ...]
Per group (pack, n): scratch dir g_<pack>_n<n>/ with done.txt (resumable), hits.txt; when the group is finished the
repo files code/linux/bank_reach/reach_<pack>_n<n>.txt (key reach) and deals_<pack>_n<n>.txt are written.
Progress: groups_progress.log.
"""
import sys, os, gzip, glob, time
import multiprocessing as mp
from collections import Counter, defaultdict
sys.path.insert(0, './code/gpu_bmn')
import process_skeleton as ps

REPO = './'
OUTDIR = f'{REPO}/code/linux/bank_reach'
HALF = 0


def work(key):
    p, q = key.split('/')
    st = ps.loop_of((p, q, 0))
    if not st:
        return key, 'noloop', []
    dl, comp = ps.rewind(st, HALF, 120)
    return key, ('yes' if dl else 'no') if comp else ('yes' if dl else 'cut'), sorted(dl)


def init(h):
    global HALF
    HALF = h


def pack_of(deck):
    return ''.join(sorted(c for c in deck if c != '-'))


def known_deals(pack, n):
    """deals (no '/') of this pack and size from results/decks, reduced packs, standard pack; patterns (H) separately."""
    known, pats = set(), set()
    ranks = set(pack)
    c = pack.count(pack[0])
    full = ranks == set('JQKA') and all(pack.count(r) == c for r in 'JQKA')
    if full:
        f = f'{REPO}/results/decks/c{c}_n{n}.txt.gz'
        if os.path.exists(f):
            for l in gzip.open(f, 'rt'):
                if not l.startswith('#'):
                    x = l.split()
                    if len(x) > 3:
                        known.add(x[3].replace('/', ''))
        if c == 4 and n == 52:
            known |= {l.strip().replace('/', '') for l in open(f'{REPO}/results/standard_pack/deals_52_all.txt') if '/' in l}
        for l in open(f'{REPO}/results/INFINITE_PATTERNS_JACK_ONLY.txt'):
            x = l.split()
            if len(x) >= 4 and x[0] == str(c) and x[1] == str(n):
                pats.add(x[3].replace('/', ''))
    else:
        files = [f'{REPO}/results/reduced_packs/all_reduced_inf.txt'] + glob.glob(f'{REPO}/results/reduced_packs/hunt_cpu/*.txt') \
            + glob.glob(f'{REPO}/results/reduced_packs/hunt_gpu/*.txt')
        for f in files:
            for l in open(f):
                for w in l.split():
                    if '/' in w:
                        d = w.replace('/', '')
                        if len(d) == n and pack_of(d) == pack:
                            known.add(d)
    return known, pats


def main():
    workers = int(sys.argv[1])
    skip = set(sys.argv[2:])
    groups = defaultdict(list)
    for f in sorted(glob.glob(f'{REPO}/results/cycle_bank/bank_0*.txt.gz')):
        for l in gzip.open(f, 'rt'):
            if l.startswith('#'):
                continue
            key, pack, n, T, reach = l.split()
            n = int(n)
            if reach == 'unknown' and n % 2 == 0 and n <= 52 and f'{pack}:{n}' not in skip:
                groups[(pack, n)].append(key)
    order = sorted(groups, key=lambda g: -len(groups[g]))
    os.makedirs(OUTDIR, exist_ok=True)
    log = open('groups_progress.log', 'a')
    log.write(f'{time.ctime()}: {len(order)} groups, {sum(len(v) for v in groups.values())} cycles, {workers} workers\n')
    log.flush()
    for pack, n in order:
        keys = groups[(pack, n)]
        gdir = f'g_{pack}_n{n}'
        os.makedirs(gdir, exist_ok=True)
        if os.path.exists(f'{gdir}/FINISHED'):
            continue
        done = {}
        if os.path.exists(f'{gdir}/done.txt'):
            for l in open(f'{gdir}/done.txt'):
                k, r, nd = l.split()
                done[k] = r
        todo = [k for k in keys if k not in done]
        known, pats = known_deals(pack, n)
        log.write(f'{time.strftime("%H:%M:%S")} group {pack} n={n}: {len(keys)} cycles, {len(todo)} to do, {len(known)} known deals, {len(pats)} patterns\n')
        log.flush()
        fd, fh = open(f'{gdir}/done.txt', 'a'), open(f'{gdir}/hits.txt', 'a')
        t0 = time.time(); k = 0; cnt = Counter()
        with mp.Pool(workers, initializer=init, initargs=(n // 2,)) as pool:
            for key, reach, deals in pool.imap_unordered(work, todo, chunksize=32):
                k += 1
                cnt[reach] += 1
                for d in deals:
                    h = ''.join('H' if c in 'QKA' else c for c in d)
                    tag = 'known' if d in known else ('pattern' if h in pats else 'NEW')
                    cnt['deal_' + tag] += 1
                    fh.write(f'{key} {d[:n // 2]}/{d[n // 2:]} {tag}\n')
                if deals:
                    fh.flush()
                fd.write(f'{key} {reach} {len(deals)}\n')
                done[key] = reach
                if k % 5000 == 0 or k == len(todo):
                    fd.flush()
                    el = time.time() - t0
                    log.write(f'{time.strftime("%H:%M:%S")}   {pack} n={n}: {k}/{len(todo)} {dict(cnt)} {el:.0f}s, '
                              f'ETA {el / k * (len(todo) - k) / 60:.0f} min\n')
                    log.flush()
        fd.close(); fh.close()
        tag = f'c4' if pack == 'AAAAJJJJKKKKQQQQ' else pack
        with open(f'{OUTDIR}/reach_{tag}_n{n}.txt', 'w') as out:
            out.write(f'# bank cycles of pack {pack}, {n} cards, reach unknown in export 133f06d; complete rewind '
                      f'(process_skeleton.rewind, 120 s, 300k cap). reach: yes / no / cut (rewind not complete)\n')
            for key in keys:
                out.write(f'{key} {done[key]}\n')
        hits = [l for l in open(f'{gdir}/hits.txt')]
        if hits:
            with open(f'{OUTDIR}/deals_{tag}_n{n}.txt', 'w') as out:
                out.write('# cycle_key deal tag (known = in results/decks or reduced_packs lists; pattern = in a Jack-only pattern; NEW = in neither)\n')
                out.writelines(hits)
        open(f'{gdir}/FINISHED', 'w').write(time.ctime() + '\n')
        log.write(f'{time.strftime("%H:%M:%S")} group {pack} n={n} FINISHED: {dict(cnt)}\n')
        log.flush()
    log.write(f'{time.ctime()}: all groups finished\n')


if __name__ == '__main__':
    main()

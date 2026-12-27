"""Theory step 1: what blocks the backward trees? One cycle per skeleton of the census (88 mixed groups, 9,456
skeletons). Complete backward tree (Lemma R1 predecessors). Per tree: depth, size, best balance (largest smaller hand,
target n/2), and every dead leaf (position with no predecessor) classified by the tail of the leader's hand:
'X+k' = last court X followed by k blanks (R1 needs k = pen(X)), 'none' = no court in the hand.
Output block_rows.tsv, block.log. 4 processes."""
import sys, os, glob, collections, time
import multiprocessing as mp
sys.path.insert(0, './code/gpu_bmn')
import process_skeleton as ps
CALL = '/tmp/bmn_scratch/census/call'
D = os.path.dirname(os.path.abspath(__file__))


def tail(w):
    k = 0
    for c in reversed(w):
        if c == '-': k += 1
        else: return f'{c}+{k}'
    return 'none'


def tree(item):
    pack, n, sid, reach, key = item
    p, q = key.split('/'); st = ps.loop_of((p, q, 0))
    if not st: return item, None
    cyc = set(st); seen = set(st); frontier = set(st); depth = 0; leaves = collections.Counter(); leafbal = collections.Counter()
    best = max(min(len(a), len(b)) for a, b, _ in st); entries = 0; t0 = time.time()
    while frontier and len(seen) < 300000 and time.time() - t0 < 120:
        nxt = set()
        for s in frontier:
            pr = ps.predecessors(s)
            new = [x for x in pr if x not in cyc]
            if s in cyc and new: entries += 1
            if not pr:
                w = (s[0], s[1])[s[2]]
                leaves[tail(w)] += 1; leafbal[n // 2 - min(len(s[0]), len(s[1]))] += 1
            for x in pr:
                if x not in seen:
                    seen.add(x); nxt.add(x); best = max(best, min(len(x[0]), len(x[1])))
        if nxt: depth += 1
        frontier = nxt
    return item, (depth, len(seen) - len(cyc), n // 2 - best, entries, dict(leaves), dict(leafbal), not frontier)


def main():
    items = []
    for f in sorted(glob.glob(f'{CALL}/*_n*.tsv')):
        b = os.path.basename(f)
        if b.startswith('skel_'): continue
        pack, n = b[:-4].rsplit('_n', 1); n = int(n); got = set()
        for l in open(f):
            x = l.rstrip('\n').split('\t')
            if len(x) >= 7 and x[6] not in got and x[1] in ('yes', 'no'):
                got.add(x[6]); items.append((pack, n, x[6], x[1], x[0]))
    log = open(f'{D}/block.log', 'w'); t0 = time.time()
    log.write(f'{len(items)} skeletons\n'); log.flush()
    with mp.Pool(4) as pool, open(f'{D}/block_rows.tsv', 'w') as fo:
        for j, (it, r) in enumerate(pool.imap_unordered(tree, items, chunksize=8)):
            if r is None: continue
            depth, size, short, entries, leaves, leafbal, comp = r
            fo.write('\t'.join(map(str, list(it) + [depth, size, short, entries, comp, leaves, leafbal])) + '\n')
            if (j + 1) % 1000 == 0:
                log.write(f'{j + 1}/{len(items)} {time.time() - t0:.0f}s\n'); log.flush()
    log.write(f'finished {time.time() - t0:.0f}s\n')


if __name__ == '__main__':
    main()

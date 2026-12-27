"""Closure test: every allowed placement of free courts of every known cycle (all packs, sizes).
Writes only to the scratch folder. Progress to stderr. Resumable via closure_done.jsonl.
Phase 1: predicted cycles not among known cycles of the same label -> closure_new_cycles.jsonl
"""
import json, os, sys, time
from collections import Counter, defaultdict
sys.path.insert(0, './code/gpu_bmn')
import process_skeleton as ps          # pure functions only (loop_of, rewind)
from cyc import load, PEN
from skel import decompose

SRC = './results/cycles/cycles.jsonl'
DONE = 'closure_done.jsonl'
NEW = 'closure_new_cycles.jsonl'
CAP = 3_000_000   # max placements enumerated per cycle


def canon(states):
    return min(ps.norm(s) for s in states)


def multinom(cnt):
    from math import factorial
    t = factorial(sum(cnt.values()))
    for v in cnt.values():
        t //= factorial(v)
    return t


def placements(free, d, cnt):
    """all rank assignments to free labels (in order) using multiset cnt with PEN > d."""
    ranks = sorted(cnt)
    out = []
    cur = []

    def rec(i):
        if i == len(free):
            out.append(tuple(cur))
            return
        for x in ranks:
            if cnt[x] and PEN[x] > d[free[i]]:
                cnt[x] -= 1
                cur.append(x)
                rec(i + 1)
                cur.pop()
                cnt[x] += 1
    rec(0)
    return out


def main():
    recs = list(load(SRC))
    known = defaultdict(set)        # label -> canonical cycles
    for r in recs:
        st = ps.loop_of((r['P'], r['Q'], r['lead']))
        known[r['label']].add(canon(st))
    done = set()
    if os.path.exists(DONE):
        for line in open(DONE):
            done.add(json.loads(line)['key'])
    seen_new = set()
    if os.path.exists(NEW):
        for line in open(NEW):
            seen_new.add(tuple(json.loads(line)['canon']))
    GEN = 'closure_generated.txt'   # canonical cycles produced by closures done so far (same skeleton => same closure)
    generated = set()
    if os.path.exists(GEN):
        for line in open(GEN):
            generated.add(tuple(json.loads(line)))
    fg = open(GEN, 'a')
    t0 = time.time()
    fd = open(DONE, 'a')
    fn = open(NEW, 'a')
    for i, r in enumerate(recs):
        if r['key'] in done:
            continue
        own = canon(ps.loop_of((r['P'], r['Q'], r['lead'])))
        if own in generated:
            fd.write(json.dumps({'key': r['key'], 'label': r['label'], 'same_skeleton_as_earlier': True}) + '\n')
            fd.flush()
            continue
        D = decompose(r)
        free = D['free']
        rank = D['rank']
        cnt = Counter(rank[c] for c in free)
        info = {'key': r['key'], 'label': r['label'], 'nfree': len(free), 'ps': D['ps'], 'T': r['T']}
        if free and multinom(cnt) > CAP:
            info['skipped'] = multinom(cnt)
        elif free:
            pl = placements(free, D['d'], Counter(cnt))
            idx = {c: j for j, c in enumerate(free)}
            tau = D['tau']
            left = set(pl)
            lay0 = D['seqs'][0]
            norb = nnew = 0
            while left:
                f = left.pop()
                g = f
                while True:
                    g = tuple(g[idx[tau[c]]] for c in free)
                    if g == f:
                        break
                    left.discard(g)
                norb += 1
                fm = dict(zip(free, f))
                P = ''.join(fm.get(c, rank[c]) for c in lay0[0])
                Q = ''.join(fm.get(c, rank[c]) for c in lay0[1])
                st = ps.loop_of((P, Q, lay0[2]))
                assert st, 'exchange lemma violated?!'
                cn = canon(st)
                if cn not in generated:
                    generated.add(cn)
                    fg.write(json.dumps(cn) + '\n')
                if cn not in known[r['label']]:
                    nnew += 1
                    if cn not in seen_new:
                        seen_new.add(cn)
                        fn.write(json.dumps({'label': r['label'], 'canon': cn, 'T': len(st),
                                             'from': r['key']}) + '\n')
                        fn.flush()
            info.update(placements=len(pl), cycles=norb, new=nnew)
        fd.write(json.dumps(info) + '\n')
        fd.flush()
        if i % 200 == 0:
            el = time.time() - t0
            print(f'{i+1}/{len(recs)} cycles, {len(seen_new)} new cycles so far, {el:.0f}s', file=sys.stderr, flush=True)
    print(f'done: {len(recs)} cycles, {len(seen_new)} new cycles, {time.time()-t0:.0f}s', file=sys.stderr)


if __name__ == '__main__':
    main()

"""Standard pack: 258 cycles from the 8,064 deals -> skeletons -> all cycles each skeleton carries."""
import sys, json
from collections import Counter, defaultdict
from itertools import permutations
from skel import decompose, PEN

DEALS = './results/standard_pack/deals_52_all.txt'


def step(st):
    """rank-level trick on state (P, Q, lead); returns next state or None."""
    h = [list(st[0]), list(st[1])]
    h = [__import__('collections').deque(x) for x in h]
    lead = st[2]
    pile = []
    cur = lead
    owed = None
    while True:
        if not h[cur]:
            return None
        c = h[cur].popleft()
        pile.append(c)
        if c in PEN:
            owed = PEN[c]
            cur ^= 1
        elif owed is None:
            cur ^= 1
        else:
            owed -= 1
            if owed == 0:
                w = cur ^ 1
                h[w].extend(pile)
                return (''.join(h[0]), ''.join(h[1]), w)


def cycle_of(st):
    seen = {}
    t = 0
    while st not in seen:
        seen[st] = t
        st = step(st)
        t += 1
    # st is on the cycle
    cyc = [st]
    x = step(st)
    while x != st:
        cyc.append(x)
        x = step(x)
    return cyc


def main():
    cycles = {}
    for line in open(DEALS):
        line = line.strip()
        if not line or '/' not in line:
            continue
        p, q = line.split('/')[:2]
        cyc = cycle_of((p, q, 0))
        key = min(cyc)
        if key not in cycles:
            cycles[key] = cyc
    print('distinct cycles from deals:', len(cycles))
    known = set()
    for c in cycles.values():
        known.update(c)

    skel_groups = defaultdict(list)
    out = []
    for key, cyc in cycles.items():
        r = {'P': key[0], 'Q': key[1], 'lead': key[2]}
        D = decompose(r)
        fs = set(D['free'])
        rank = D['rank']
        # skeleton trajectory id: min skeleton string over one skeleton period
        def sk(sq):
            return (''.join('*' if c in fs else rank[c] for c in sq[0]),
                    ''.join('*' if c in fs else rank[c] for c in sq[1]), sq[2])
        sid = min(sk(D['seqs'][t]) for t in range(D['ps']))
        skel_groups[sid].append((key, D))
        out.append((len(cyc), D['ps'], len(D['free']), Counter(rank[c] for c in D['free']),
                    Counter(D['d'].values())))
    print('skeletons:', len(skel_groups))
    print('(T, skeleton period, #free) -> cycles:',
          sorted(Counter((a, b, c) for a, b, c, _, _ in out).items()))

    total_pred = 0
    new_states = []
    for sid, members in skel_groups.items():
        key, D = members[0]
        rank = D['rank']
        free = D['free']
        ranks_multiset = sorted(rank[c] for c in free)
        # all valid assignments: permutations of the multiset with pen > d
        valid = set()
        for perm in set(permutations(ranks_multiset)):
            if all(PEN[x] > D['d'][c] for c, x in zip(free, perm)):
                valid.add(perm)
        idx = {c: i for i, c in enumerate(free)}
        tau = D['tau']
        orbits = []
        left = set(valid)
        while left:
            f = left.pop()
            orb = [f]
            g = f
            while True:
                g = tuple(g[idx[tau[c]]] for c in free)
                if g == f:
                    break
                orb.append(g)
                left.discard(g)
            orbits.append(orb)
        # for each orbit: build the starting rank state and check against known cycles
        lay0 = D['seqs'][0]
        n_known = 0
        for orb in orbits:
            f = orb[0]
            fmap = dict(zip(free, f))
            P = ''.join(fmap.get(c, rank[c]) for c in lay0[0])
            Q = ''.join(fmap.get(c, rank[c]) for c in lay0[1])
            st = (P, Q, lay0[2])
            if st in known:
                n_known += 1
            else:
                new_states.append(st)
        total_pred += len(orbits)
        print(f'skeleton: members {len(members)}, T of members {sorted(Counter(len(cycles[m[0]]) for m in members).items())}, '
              f'skel period {D["ps"]}, free {len(free)} {dict(Counter(ranks_multiset))}, d {dict(Counter(D["d"].values()))}, '
              f'valid assignments {len(valid)}, cycles predicted {len(orbits)} '
              f'(orbit lengths {sorted(Counter(len(o) for o in orbits).items())}), already known {n_known}')
    print('\nTOTAL predicted cycles', total_pred, 'known', len(cycles), 'new', len(new_states))
    with open('new_cycles_52.txt', 'w') as fh:
        for st in new_states:
            fh.write(f'{st[0]}/{st[1]} {st[2]}\n')


main()

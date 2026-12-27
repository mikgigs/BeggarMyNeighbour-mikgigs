"""Step b: profile and compare the 24 skeletons of the standard pack."""
import io, contextlib, sys
from collections import Counter, defaultdict
with contextlib.redirect_stdout(io.StringIO()):
    import std52
from std52 import cycle_of, DEALS
from skel import decompose
def minper(w, swap=False):
    T = len(w)
    for d in range(1, T + 1):
        if T % d == 0 and all(w[i] == w[(i + d) % T] for i in range(T)):
            return d
from cyc import analyse

sw = lambda s: (s[1], s[0], 1 - s[2])
cyc = {}
for line in open(DEALS):
    line = line.strip()
    if '/' not in line:
        continue
    p, q = line.split('/')[:2]
    c = cycle_of((p, q, 0))
    key = min(min(c), min(sw(x) for x in c))
    cyc.setdefault(key, c)

skels = {}
for key, c in cyc.items():
    D = decompose({'P': key[0], 'Q': key[1], 'lead': key[2]})
    fs = set(D['free']); rk = D['rank']
    def sk(sq):
        return (''.join('*' if x in fs else rk[x] for x in sq[0]), ''.join('*' if x in fs else rk[x] for x in sq[1]), sq[2])
    traj = [sk(D['seqs'][t]) for t in range(D['ps'])]
    sid = min(min(traj), min(sw(s) for s in traj))
    if sid in skels:
        skels[sid]['cycles'].append(len(c)); continue
    a = analyse({'P': key[0], 'Q': key[1], 'lead': key[2]})
    tr = a['tricks'][:D['ps']]
    wins = Counter(w for _, w, _, _ in tr)
    cards = sum(l for _, _, l, _ in tr)
    junc = sum(1 for s in traj if min(len(s[0]), len(s[1])) == 2)
    sizes = [len(s[0]) for s in traj]
    finals = Counter(f for _, _, _, f in tr)
    wp = minper(tr, False)
    # rigid (non-free) courts in the skeleton
    rigid = Counter(ch for ch in sid[0] + sid[1] if ch in 'JQKA')
    skels[sid] = dict(ps=D['ps'], free=''.join(sorted(rk[x] for x in D['free'])), wins=sorted(wins.values()),
                      cards=cards, junc=junc, hand_range=(min(sizes), max(sizes)), finals=dict(finals),
                      wordper=wp, rigid=dict(rigid), cycles=[len(c)], traj=traj)

print('skel | free | rigid courts | tricks won (per skeleton period) | cards played | junction positions | finals of tricks | word unit')
for sid, s in sorted(skels.items(), key=lambda kv: (kv[1]['ps'], kv[1]['free'])):
    print(f"{s['ps']:3d} | {s['free']:8s} | {s['rigid']} | {s['wins']} | {s['cards']} | {s['junc']} | {s['finals']} | {s['wordper']}")

# Group the 13-family skeletons by their trick word (winner bits + final court + pile length) up to rotation.
def word_rot(tr):
    w = [(a ^ b, f, l) for (a, b, l, f) in tr]
    rots = [tuple(w[i:] + w[:i]) for i in range(len(w))]
    return min(rots)

print('\nSkeleton strings (one representative position, * = free court):')
for sid, s in sorted(skels.items(), key=lambda kv: (kv[1]['ps'], kv[1]['free'])):
    print(f"  {s['ps']:3d} {s['free']:8s} {sid[0]}/{sid[1]} lead {sid[2]}")

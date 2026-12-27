import sys, itertools, collections
P = {'J': 1, 'Q': 2, 'K': 3, 'A': 4}
def oncycle(a, b, cap=20000):
    h = [collections.deque(a), collections.deque(b)]; p = 0; st = (a, b)
    for _ in range(cap):
        pile = []; battle = 0; tp = 1; q = p
        while tp > 0:
            if not h[q]: return False
            c = h[q].popleft(); pile.append(c)
            if c == '-':
                if battle: tp -= 1
                else: q ^= 1
            else: battle = 1; tp = P[c]; q ^= 1
        q ^= 1; h[q].extend(pile); p = q
        if p == 0 and (''.join(h[0]), ''.join(h[1])) == st: return True
    return False
def real(pos):   # pos from lazy: 'A/K..' all-A with word W giving which are free
    return pos
W = sys.argv[1]; lines = [l.split()[-1] for l in open(sys.argv[2]) if l.startswith('H')]
nw = W.replace('/', '')
cnt = collections.Counter(c for c in nw if c in 'QKA'); left = {r: 4 - cnt[r] for r in 'QKA'}
pool = ''.join(r * left[r] for r in 'QKA'); good = 0
for pos in lines:
    a, b = pos.split('/'); s = a + '/' + b; idx = [i for i, c in enumerate(s) if c not in '-/']
    star = [i for k, i in enumerate(idx) if nw[k] == '*']
    ok = False
    for perm in set(itertools.permutations(pool)):
        t = list(s)
        for i, r in zip(star, perm): t[i] = r
        x, y = ''.join(t).split('/')
        if oncycle(x, y): ok = True; break
    good += ok
print(len(lines), 'all-A hits;', good, 'with a real filling on a cycle')

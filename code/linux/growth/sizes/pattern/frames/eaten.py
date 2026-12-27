import collections
exec(open('rung.py').read().split('\ndef one(')[0])
from multiprocessing import Pool
def one(x):
    n, s, p, r, m = x
    if int(m) < 0: return None
    st = cyc(s); L = len(st); sm = [min(len(a), len(b)) for a, b, q in st]
    i = max(range(L), key=lambda k: sm[k]); k = i
    while sm[(k - 1) % L] < sm[k % L]: k -= 1
    start = sm[k % L]; E = []
    for t in range(k, i):
        a, b, q = st[t % L]; small = 0 if len(a) < len(b) else 1
        pile, w = trick(a, b, q); E += [c for pl, c in pile if pl != small]
    # the trick that ends the climb (smaller hand loses)
    a, b, q = st[i % L]; small = 0 if len(a) < len(b) else 1; pile, w = trick(a, b, q)
    stop = ''.join(('s' if pl == small else 'b') + c for pl, c in pile if c != '-')
    return p, frame_of(p), int(n), int(m), start, ''.join(E), stop, r == 'True'
R = [l.rstrip('\n').split('\t') for l in open('ceil_s.tsv')]
with Pool(10) as pool: out = [y for y in pool.imap_unordered(one, R) if y]
print('climb start size:', collections.Counter(y[4] for y in out))
print('M == start + eaten cards:', sum(y[3] == y[4] + len(y[5]) for y in out), 'of', len(out))
pe = collections.defaultdict(set)
for y in out: pe[y[0]].add(y[5])
print('patterns where the eaten block (with gaps) is identical in all skeletons:', sum(len(v) == 1 for v in pe.values()), 'of', len(pe))
fe = collections.defaultdict(collections.Counter)
for y in out: fe[y[1]][(y[5], y[6])] += 1
for f in ['**K**J|_|_K/KJ', '*AJ|_|_KKAK/K*J', '*QJ|_|_QKQK/K*J', '**J|_|_K/K*J', '******J|_|_/J']:
    print(f'\n{f}:'); [print(f'   {c:4d}  eaten {e:28s} M={2 + len(e):2d}  losing trick {st}') for (e, st), c in fe[f].most_common(4)]
print('\nlosing tricks (courts in order):', collections.Counter(y[6] for y in out).most_common(8))

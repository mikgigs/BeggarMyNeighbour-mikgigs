"""Pattern mutation. Base words = sizes/pattern/words.txt plus filled words of the cycles in the new files whose court
pattern is not in words.txt. Mutations of a filled court word (16 courts, 'A/B'): swap two courts of different rank
(any positions, so a working court can change rank or trade places with a free one), and move the split '/' by one
(a court crosses to the other hand). Writes base words not in words.txt to words_extra.txt and all mutated words that
are not base words to words_mut.txt ('word parentword').
Usage: pat_mutate.py WORKERS"""
import sys, glob, collections
from multiprocessing import Pool
sys.path.insert(0, './code/linux/growth')
from fill_new import SC, decompose
G = './code/linux/growth/'; O = G + 'sizes/pattern/'
def filled(k):
    """(pattern, filled word) at the canonical skeleton position of cycle k"""
    p, q = k.split('/')
    try: D = decompose({'P': p, 'Q': q, 'lead': 0})
    except Exception: return None
    fs = set(D['free']); rk = D['rank']; best = None
    for t in range(D['ps']):
        a, b, l = D['seqs'][t]
        A = ''.join('*' if x in fs else rk[x] for x in a); B = ''.join('*' if x in fs else rk[x] for x in b)
        RA = ''.join(rk[x] for x in a); RB = ''.join(rk[x] for x in b)
        s, w = (A + '/' + B, RA + '/' + RB) if l == 0 else (B + '/' + A, RB + '/' + RA)
        if best is None or s < best[0]: best = (s, w)
    return best[0].replace('-', ''), best[1].replace('-', '')
if __name__ == '__main__':
    W = int(sys.argv[1])
    base = {}; pats = set()
    for l in open(O + 'words.txt'):
        x = l.split(); base[x[0]] = 'bank'; pats.add(x[1])
    files = glob.glob(G + 'sizes/new_*.txt') + glob.glob(G + 'sizes/bridge/new_*.txt') + [G + 'new_36_round0.txt', G + 'ALL_NEW_52.txt']
    keys = set()
    for fn in files:
        for l in open(fn):
            x = l.split()
            if x and not l.startswith('#') and '/' in x[0] and len(x) > 2 and x[1] == 'AAAAJJJJKKKKQQQQ': keys.add(x[0])
    extra = collections.defaultdict(collections.Counter)
    with Pool(W) as pool:
        for r in pool.imap_unordered(filled, sorted(keys), chunksize=32):
            if r and r[0] not in pats: extra[r[0]][r[1]] += 1
    with open(O + 'words_extra.txt', 'w') as f:
        for pat, c in extra.items():
            for w, _ in c.most_common(3): f.write(f'{w} {pat}\n'); base[w] = 'new'
    print(len(keys), 'new-file cycles;', len(extra), 'new patterns:', sorted(extra))
    mut = {}
    for w in base:
        a, b = w.split('/'); s = a + b; L = len(a)
        for i in range(len(s)):
            for j in range(i + 1, len(s)):
                if s[i] != s[j]:
                    t = list(s); t[i], t[j] = t[j], t[i]; t = ''.join(t); m = t[:L] + '/' + t[L:]
                    if m not in base: mut.setdefault(m, w)
        for L2 in (L - 1, L + 1):
            if 1 <= L2 < len(s):
                m = s[:L2] + '/' + s[L2:]
                if m not in base: mut.setdefault(m, w)
    with open(O + 'words_mut.txt', 'w') as f:
        for m, w in sorted(mut.items()): f.write(f'{m} {w}\n')
    print(len(base), 'base words ->', len(mut), 'mutated words -> words_mut.txt')

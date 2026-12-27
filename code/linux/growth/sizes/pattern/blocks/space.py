"""Size of the block-word space: words of 4 Jack blocks from the 45 known blocks, split (3,1),(2,2),(1,3), first-hand
tail from the 20 known tails, second-hand tail empty; legal if 12 non-Jack courts with Q,K,A <= 4 each ('*' fillable).
Writes cand.txt (block words not among the 136)."""
import json, collections, itertools
rows = json.load(open('pats.json')); known = {r['p'] for r in rows}
B = sorted({b for r in rows for b in r['A'] + r['B']}); T = sorted({r['tA'] for r in rows})
def legal(s):
    c = collections.Counter(s)
    return len(s) == 12 and c['Q'] <= 4 and c['K'] <= 4 and c['A'] <= 4
cnt = collections.Counter(); out = []
for split in ((3, 1), (2, 2), (1, 3)):
    for bl in itertools.product(B, repeat=4):
        for t in T:
            s = ''.join(bl) + t
            if not legal(s): continue
            a = ''.join(x + 'J' for x in bl[:split[0]]) + t; b = ''.join(x + 'J' for x in bl[split[0]:])
            w = a + '/' + b; cnt[split] += 1
            if w not in known: out.append(w)
print('legal block words:', dict(cnt), 'total', sum(cnt.values()), '; not known', len(out))
open('cand.txt', 'w').write(''.join(w + '\n' for w in out))

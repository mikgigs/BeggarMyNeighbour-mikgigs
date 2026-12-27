"""Step 1: every known full-pack pattern as a word of Jack blocks. A hand = block J block J ... tail; a block is the
run of Q/K/A/* before a Jack. Output pats.tsv: pattern sizes w(working) hand-split blocks tails; summary on stdout."""
import collections, json
R = './'
P = {}
for l in open(R + 'code/linux/growth/sizes/pattern/complete/patterns_all.tsv'):
    if l[0] == '#': continue
    x = l.rstrip('\n').split('\t')
    if len(x) < 6: continue
    P[x[0]] = dict(sizes=[int(v) for v in x[4].split(',') if v.isdigit()], reach=[int(v) for v in x[5].split(',') if v.isdigit()], M=x[2])
for l in open(R + 'code/windows/patterns/alla/patterns_extra.txt'):
    if l[0] != '#' and l.strip(): P.setdefault(l.split()[0], dict(sizes=[38], reach=[], M='?'))
def dec(p):
    out = []
    for h in p.split('/'):
        segs = h.split('J'); out.append((segs[:-1], segs[-1]))   # blocks (before each J), tail
    return out
rows = []; blk = collections.Counter(); tails = collections.Counter(); splits = collections.Counter()
for p, d in P.items():
    (ba, ta), (bb, tb) = dec(p)
    w = sum(c in 'JQKA' for c in p)
    rows.append(dict(p=p, sizes=d['sizes'], reach=d['reach'], w=w, A=ba, B=bb, tA=ta, tB=tb))
    blk.update(ba + bb); tails[(ta, tb)] += 1; splits[(len(ba), len(bb))] += 1
json.dump(rows, open('pats.json', 'w'))
print(len(rows), 'patterns; Jacks per pattern', collections.Counter(len(r['A']) + len(r['B']) for r in rows))
print('split of the 4 Jack blocks (hand A, hand B):', dict(splits))
print('distinct blocks:', len(blk)); print(' ', blk.most_common(40))
print('distinct tails (A, B):', len(tails)); print(' ', tails.most_common(15))
# shape of a block: length and kinds
sh = collections.Counter((len(b), ''.join(sorted(set(b)))) for b in blk.elements())
print('block lengths:', sorted(collections.Counter(len(b) for b in blk.elements()).items()))

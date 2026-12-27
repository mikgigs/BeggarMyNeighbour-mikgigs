"""Court patterns of the full-pack skeletons: strip the blanks from every census skeleton (canonical position) ->
court pattern ('*' = free court). For each pattern keep up to TOP real fillings (court ranks at that position of a
representative cycle), most frequent first. Output lines: 'filledword pattern nsizes sizes ndealsizes'.
Usage: pattern_words.py TOP OUTFILE [PACK]"""
import sys, glob, collections
SC = '/tmp/bmn_scratch'
sys.path.insert(0, SC + '/perm')
from skel import decompose
TOP = int(sys.argv[1]); P = SC + '/census/call/'; PACK = sys.argv[3] if len(sys.argv) > 3 else 'AAAAJJJJKKKKQQQQ'
pat_sizes = collections.defaultdict(set); pat_deal = collections.defaultdict(set); fills = collections.defaultdict(collections.Counter)
for f in glob.glob(P + f'skel_{PACK}_n*.tsv'):
    n = int(f.split('_n')[1][:-4]); sk = {}
    for l in open(f):
        sid, s = l.rstrip('\n').split('\t'); sk[sid] = s
    rep = {}; deal = set()
    for l in open(P + f'{PACK}_n{n}.tsv'):
        x = l.rstrip('\n').split('\t')
        rep.setdefault(x[-1], x[0])
        if x[1] == 'yes': deal.add(x[-1])
    for sid, s in sk.items():
        pat = s.replace('-', ''); pat_sizes[pat].add(n)
        if sid in deal: pat_deal[pat].add(n)
        if sid not in rep: continue
        p, q = rep[sid].split('/'); D = decompose({'P': p, 'Q': q, 'lead': 0}); fs = set(D['free']); rk = D['rank']
        for t in range(D['ps']):
            a, b, l = D['seqs'][t]
            A = ''.join('*' if x in fs else rk[x] for x in a); B = ''.join('*' if x in fs else rk[x] for x in b)
            if (A + '/' + B if l == 0 else B + '/' + A) == s:
                RA = ''.join(rk[x] for x in a); RB = ''.join(rk[x] for x in b)
                w = (RA + '/' + RB if l == 0 else RB + '/' + RA).replace('-', '')
                fills[pat][w] += 1; break
with open(sys.argv[2], 'w') as o:
    for pat in sorted(pat_sizes, key=lambda p: (-len(pat_deal[p]), -len(pat_sizes[p]))):
        for w, _ in fills[pat].most_common(TOP):
            o.write(f'{w} {pat} {len(pat_sizes[pat])} {",".join(map(str, sorted(pat_sizes[pat])))} {len(pat_deal[pat])}\n')
print(len(pat_sizes), 'patterns,', sum(min(TOP, len(fills[p])) for p in pat_sizes), 'filled words ->', sys.argv[2])

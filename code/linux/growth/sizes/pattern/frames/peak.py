import sys, collections, glob, itertools
exec(open('ceil_s.py').read().split('def one')[0])
R=[l.rstrip('\n').split('\t') for l in open('ceil_s.tsv')]
want={}
for n,s,p,r,m in R:
    fr=frame_of(p)
    if fr in ('*AJ|_|_KKAK/K*J','**K**J|_|_K/KJ'):
        want.setdefault((fr,int(n)),(s,p,int(m)))
for (fr,n),(s,p,m) in sorted(want.items()):
    if n not in (44,46,52): continue
    st=cyc(s); L=len(st)
    sm=[min(len(a),len(b)) for a,b,q in st]; i=max(range(L),key=lambda k:sm[k])
    print(f'\n### {fr} n={n} M={m} pattern {p}; cycle {L} states; smaller-hand size along the cycle:')
    print('   ',sm)
    for k in range(i-3,i+2):
        a,b,q=st[k%L]; print(f'   t={k%L:3d} leader={q} {a:>34s} / {b}')

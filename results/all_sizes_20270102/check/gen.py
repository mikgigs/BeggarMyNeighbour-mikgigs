# builds games of the gap formula directly from its statement; W=20; own choice of courts for every (p,B)
from itertools import combinations
R={1:'J',2:'Q',3:'K',4:'A'}
def ext(p,B):
    L=[q for q in (1,2,3,4) for _ in range(4)]; L.remove(p)
    for c in combinations(range(15),5):
        if sum(L[i] for i in c)==B: return L,{i:2 for i in c}
    for a in range(15):
        for c in combinations([i for i in range(15) if i!=a],2):
            if 3*L[a]+sum(L[i] for i in c)==B: return L,{a:4,**{i:2 for i in c}}
def game(p,B,s):
    L,x=ext(p,B); N=15; g=''
    for t in range(N):
        q0=L[t-1]; q=L[t]; w=x.get((t-1)%N,1)       # weight belongs to the court before
        i0=s-q0; i=s-q; r=2*(i0+p)+1
        assert r*w-p-i-1-q>=0 and s>=4
        G=2*r*w-i0-i-2*p-1-q; assert G>=0
        g+='-'*G+R[q]
    return g+'-'*L[-1]+'/'+'-'*(s-L[-1])+R[p]+'-'*p
best={}
for p in (1,2,3,4):
    for B in range(5,21):
        for s in range(8,60):
            n=51*s+54*p-4*B-79; h=game(p,B,s); assert len(h)-1==n
            assert all(h.count(c)==4 for c in 'JQKA')
            best.setdefault(n,h)
S=sorted(best); m=max(k for k in range(1,2900) if k not in best); print('first n with all from there on:',m+1,'period residues',len({min(k for k in S if k%51==r) for r in range(51)}))
with open('g.txt','w') as f:
    for n in range(m+1,2901): f.write('%d %s\n'%(n,best[n]))

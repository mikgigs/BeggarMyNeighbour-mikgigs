# one table n -> position for 24..N0 and the 64 series of the proof
import gzip
T={}
for l in open('seeds.txt'):
    k,n=l.split()
    if int(n)<79: T.setdefault(int(n),k)
for f in ['cyc.txt','c8/filled.txt','c30/filled.txt']+['hit_%d.txt'%i for i in range(8)]:
    for l in open(f): n,k=l.split(); T.setdefault(int(n),k)
# the proof: n = 51 s + 54 p - 4B - 79, p=1..4, B=5..20, s>=8
import itertools
from functools import lru_cache
import build_pos as b
S=[];cov={}
for p in (1,2,3,4):
    cs=[q for q in (1,2,3,4) for _ in range(4-(q==p))]; found={}
    for sel in itertools.combinations(range(15),5): found.setdefault(sum(cs[i] for i in sel),{i:2 for i in sel})
    for i in range(15):
        for x,y in itertools.combinations([j for j in range(15) if j!=i],2): found.setdefault(3*cs[i]+cs[x]+cs[y],{i:4,x:2,y:2})
    assert set(range(5,21))<=set(found),p
    for B in range(5,21):
        w=[found[B].get(i,1) for i in range(15)]; assert sum(w)==20
        for s in (8,9,10,11,30):
            k=b.position(p,s,list(zip(cs,w))); n=51*s+54*p-4*B-79; assert len(k)-1==n,(len(k)-1,n); S.append((n,k))
        r=(54*p-4*B-79)%51; n0=51*8+54*p-4*B-79; cov[r]=min(cov.get(r,10**9),n0)
assert len(cov)==51
N0=max(cov.values())-50; print('all remainders; every size from',N0,'on by the proof')
while any((n-cov[n%51])%51==0 and n>=cov[n%51] for n in [N0-1]): N0-=1
print('exact first size from which all are covered',N0)
open('proof_games.txt','w').write(''.join('%d %s\n'%x for x in S))
miss=[n for n in range(24,1501) if n not in T]; print('table 24..1500 missing',miss)
open('games_24_1500.txt','w').write(''.join('%d %s\n'%(n,T[n]) for n in range(24,1501)))

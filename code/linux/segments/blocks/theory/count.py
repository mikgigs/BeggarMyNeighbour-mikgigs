"""The counting formula of paper 3 against direct enumeration of the orbits. Usage: python3 count.py N K,K,...  e.g. count.py 7 1,2,3 ; count.py 2 4"""
import sys,math,random,itertools,collections
from blocks import T,period,load
small=[b for b,_ in load() if len(b)<=11];A=set()
for b in random.Random(3).sample(small,int(sys.argv[1])):
    x=b
    while x not in A:A.add(x);x=T(x)
A=sorted(A);pd={b:period(b) for b in A};m=math.lcm(*pd.values());print('test set',len(A),'periods',sorted(collections.Counter(pd.values()).items()),'m',m)
ct=lambda b:(b.count('Q'),b.count('K'),b.count('A'),len(b))
def mul(f,g):
    h=collections.Counter()
    for a,x in f.items():
        for b,y in g.items():h[tuple(i+j for i,j in zip(a,b))]+=x*y
    return h
for k in map(int,sys.argv[2].split(',')):
    seen=set();orb=collections.Counter()
    for t in itertools.product(A,repeat=k):
        if t in seen:continue
        x=t;c=0
        while x not in seen:seen.add(x);x=x[1:]+(T(x[0]) if 0 else TT[x[0]],) if (TT:=globals().setdefault('TT',{b:T(b) for b in A})) else x
        orb[tuple(sum(v) for v in zip(*map(ct,t)))]+=1
    tot=collections.Counter()
    for j in range(1,k*m+1):
        d=math.gcd(j,k);f=collections.Counter()
        for b in A:
            if (j//d)%pd[b]==0:f[tuple(k//d*v for v in ct(b))]+=1
        p=collections.Counter({(0,0,0,0):1})
        for _ in range(d):p=mul(p,f)
        tot+=p
    ok=all(tot[c]==orb[c]*k*m for c in set(tot)|set(orb));print('k',k,'orbits',sum(orb.values()),'formula agrees for every content:',ok)

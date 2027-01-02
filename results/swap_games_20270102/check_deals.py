# usage: python3 check_deals.py new_deals.txt.gz
# each deal: equal hands, same cards as the cycle, replay by own rules code, reaches the listed cycle; distinct deals
import sys
from multiprocessing import Pool
from collections import deque,defaultdict
pay={'J':1,'Q':2,'K':3,'A':4}
def step(x,y):
    H=[deque(x),deque(y)];t=0;tab=[];owe=0;last=None
    while True:
        if not H[t]: return None
        c=H[t].popleft();tab.append(c)
        if c in pay: owe=pay[c];last=t;t=1-t
        elif last is None: t=1-t
        else:
            owe-=1
            if not owe: break
    H[last].extend(tab);return ''.join(H[last]),''.join(H[1-last])
def one(kv):
    k,ds=kv;q=tuple(k.split('/'));cyc=set()
    while q not in cyc: cyc.add(q);q=step(*q)
    bad=0;mx=0
    for d in ds:
        a,b=d.split('/');s=(a,b);n=0
        if len(a)!=len(b) or sorted(a+b)!=sorted(k.replace('/','')): bad+=1;continue
        while s not in cyc:
            s=step(*s);n+=1
            if s is None or n>5000: bad+=1;break
        mx=max(mx,n)
    return len(ds),bad,mx
D=defaultdict(list)
import gzip
for l in gzip.open(sys.argv[1],'rt'):
    if l[0]=='#': k=l.split()[2]
    else: D[k].append(l.strip())
with Pool(2) as P: R=P.map(one,list(D.items()),16)
print('cycles',len(R),'deals',sum(r[0] for r in R),'distinct',len({d for v in D.values() for d in v}),'bad',sum(r[1] for r in R),'longest way in',max(r[2] for r in R))

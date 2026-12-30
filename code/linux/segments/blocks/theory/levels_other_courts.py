"""The chain of levels.py with any courts in the place of the Queens (a court of penalty r gets the gap 3(2^a-2^b)-r). Up to level 6 and four courts,
only the words with Queens, or with one King, are periodic, apart from --Q-KJ and from products of periodic blocks."""
import itertools,collections,sys
from blocks import T
from multiprocessing import Pool
r={'J':1,'Q':2,'K':3,'A':4}
def word(m,a,cs,last=0):
    e=[2**m]+[2**x for x in a]+[0];g=[3*(x-y) for x,y in zip(e,e[1:])]
    g=[g[0]-4]+[x-r[c] for x,c in zip(g[1:],cs)]
    if min(g)<0:return None
    return ''.join('-'*x+c for x,c in zip(g,list(cs)+['J']))
def per(b,mx=60):
    y=b;ends=[]
    for k in range(1,mx+1):
        try:y=T(y)
        except Exception:return 0
        if not y:return 0
        if y==b:return k
    return -1
def f(x):
    b=word(*x)
    return None if b is None else (x[0],''.join(x[2]),x[1],per(b),b)
if __name__=='__main__':
    J=[(m,a,cs) for m in range(1,7) for k in range(1,5) for a in itertools.combinations(range(m-1,-1,-1),k) for cs in itertools.product('JQKA',repeat=k)]
    with Pool(4) as p:R=[x for x in p.map(f,J,50) if x]
    c=collections.defaultdict(lambda:[0,0]);
    for m,cs,a,p,b in R:
        c[cs][p>0]+=1
    print(len(R),'periodic',sum(x[3]>0 for x in R));print({k:tuple(v) for k,v in sorted(c.items(),key=lambda t:(len(t[0]),t[0])) if v[1]})
    from collections import Counter
    print([ (b,p) for m,cs,a,p,b in R if p>0 and 'J' in cs and m<=4][:40])

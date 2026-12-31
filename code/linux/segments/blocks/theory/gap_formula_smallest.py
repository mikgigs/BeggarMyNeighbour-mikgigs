# smallest cards for a given set of courts by the one-lap theorem: one court c in the short hand, the others on the long hand in the best order
from functools import lru_cache
from gap_formula import *
import sys
Q='JQKA'
def best(cnt,c,C):
    p=P[c];rest=list(cnt);rest[p-1]-=1
    if rest[p-1]<0:return None
    used=[q for q in range(1,5) if rest[q-1]]
    if not used or C<max(used):return None
    def arc(a,b): # from last court penalty a to next b : (gap,k)
        x=C-a;y=C-b;r=2*(x+p)+1;k=1
        while r*2**(k-1)-p-y-1-b<0:k+=1
        return r*2**k-x-y-2*p-1-b,k
    A={(a,b):arc(a,b) for a in used for b in used}
    res=None
    for f in used:
        @lru_cache(None)
        def go(last,rem):
            if not any(rem):return (0,'')if last==f else (10**9,'')
            z=(10**9,'')
            for b in used:
                if rem[b-1]:
                    m=list(rem);m[b-1]-=1;g=go(b,tuple(m));v=(A[last,b][0]+g[0],Q[b-1]+g[1]);z=min(z,v)
            return z
        g,o=go(f,tuple(rest))
        n=g+len(o)+f+(C-f)+1+p
        if res is None or n<res[0]:
            k=[A[P[o[t-1]],P[o[t]]][1] for t in range(len(o))];res=(n,o,k)
    return res
if __name__=='__main__':
    for name,cnt in (('4J 4Q 4K 4A',(4,4,4,4)),('4J',(4,0,0,0)),('4J 4Q',(4,4,0,0)),('4Q 4K 4A',(0,4,4,4)),('4A',(0,0,0,4)),('1J 1Q 1K 1A',(1,1,1,1))):
        L=[]
        for c in Q:
            for C in range(1,14):
                r=best(cnt,c,C)
                if r:assert check(c,r[1],C,r[2]) is True;L.append((r[0],c,C,r[1],r[2]))
        print(name,*sorted(L)[:3],sep='\n   ')

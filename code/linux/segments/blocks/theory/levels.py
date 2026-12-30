"""The level family of periodic blocks. For 2^m > 2^a1 > ... > 2^ak >= 1 let W(m; a1..ak) be the word with the blank gaps
    3(2^m-2^a1)-4,  3(2^a1-2^a2)-2,  ...,  3*2^ak-2       (k = 0: one gap 3*2^m-4)
followed by Q, Q, ..., Q, J in this order. The block map sends W(m; a) to W(m; a+1 mod m) (proved in paper 3), so every W is a periodic
block with a period that divides m. With one King instead of one Queen, k = 1, the last gap is 3*2^a1-3 (checked, not proved).
Usage: python3 levels.py [M]     checks every word up to level M (default 8, up to 768 cards)"""
import sys,itertools,collections
from blocks import T
def word(m,a,court='Q'):
    r=2 if court=='Q' else 3
    e=[2**m]+[2**x for x in a]+[0];g=[3*(x-y) for x,y in zip(e,e[1:])]
    g=[g[0]-4]+[x-r for x in g[1:]]
    return None if min(g)<0 else ''.join('-'*x+(court if i<len(g)-1 else 'J') for i,x in enumerate(g))
if __name__=='__main__':
    M=int(sys.argv[1]) if len(sys.argv)>1 else 8;n=bad=0;per=collections.Counter()
    for court in 'QK':
        for m in range(1,M+1):
            for k in range(0 if court=='Q' else 1,(m if court=='Q' else 1)+1):
                for a in itertools.combinations(range(m-1,-1,-1),k):
                    b=word(m,a,court)
                    if b is None:continue
                    n+=1;c=tuple(sorted(((x+1)%m for x in a),reverse=True));bad+=T(b,)!=word(m,c,court)
                    p=1;x=c
                    while x!=a:x=tuple(sorted(((y+1)%m for y in x),reverse=True));p+=1
                    per[p]+=1
    print('words',n,'not moved as stated',bad,'periods',dict(sorted(per.items())))

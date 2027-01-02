# Theorem: hands -^a X -^p (leads) / -^b Y -^q, n cards, m=2n-3. x = a+p if X leads, x = -(b+q) if Y leads. One trick: x -> 2x mod m.
# Infinite iff the orbit of x avoids 1,3,..,2p-1 and -1,-3,..,-(2q-1).
import sys
from two import trick,P
def pos(x,X,Y,n):
    p,q=P[X],P[Y];m=2*n-3;s=n-2-p-q
    if x<=(m-1)//2: a=x-p; return ('-'*a+X+'-'*p,'-'*(s-a)+Y+'-'*q) if 0<=a<=s else None
    b=m-x-q; return ('-'*b+Y+'-'*q,'-'*(s-b)+X+'-'*p) if 0<=b<=s else None
def orbits(X,Y,n):
    p,q=P[X],P[Y];m=2*n-3;bad={i%m for i in range(1,2*p,2)}|{-i%m for i in range(1,2*q,2)};seen=set();good=set();nc=0
    for x in range(1,m):
        if x in seen: continue
        o=[];y=x
        while y not in seen: seen.add(y);o.append(y);y=2*y%m
        if not bad&set(o): good|=set(o);nc+=1
    return good,nc
if __name__=='__main__':
    X,Y=sys.argv[1];M=int(sys.argv[2]);t=st=0;none=[]
    for n in range(2+P[X]+P[Y],M+1):
        good,nc=orbits(X,Y,n);m=2*n-3
        if not good: none.append(n)
        for x in range(1,m):
            c=pos(x,X,Y,n)
            if x in good:
                assert c and trick(c)==pos(2*x%m,X,Y,n),(n,x)
                t+=1
            elif c:   # must end
                z=c;k=0
                while z and k<=m: z=trick(z);k+=1
                assert z is None,(n,x,c); t+=1
    print(X+Y,'up to',M,'cards: every position agrees,',t,'positions; sizes without an infinite game:',len(none),none[:28],flush=True)

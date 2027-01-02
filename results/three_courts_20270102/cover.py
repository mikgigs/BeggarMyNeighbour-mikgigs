# every cycle -> its series n0 + t*D, proved by play with runs of blanks that are linear in t; then: which sizes are covered?
import sys,collections
from fractions import Fraction as F
from math import gcd
PEN=dict(J=1,Q=2,K=3,A=4)
def runs(h):
    o=[];r=0
    for x in h:
        if x=='-': r+=1
        else: o.append(r);o.append(x);r=0
    return o+[r]
def play(pos,T,ge):
    """pos: hands as [run,court,run,...,run] with runs in any linear form; ge(x) decides x>=0 (or raises). Returns the position after T tricks"""
    A,B=[list(x) for x in pos]
    for _ in range(T):
        H=[A,B];t=0;pile=[None];acc=0;owe=0;pile=[0]
        def put(x):
            pile[-1]=pile[-1]+x
        while True:
            h=H[t]
            if owe:
                # h pays: blanks in front?
                k=0
                while k<owe and ge(h[0]+(-k-1)): k+=1
                h[0]=h[0]+(-k); put(k)
                if k==owe: w=t^1;break
                if len(h)==1: raise ValueError('end')
                c=h[1];del h[:2];pile+=[c,0];owe=PEN[c];t^=1;continue
            o=H[t^1]
            # both play blanks in turn: t plays its court first if h[0]<=o[0]
            if ge(o[0]+h[0]*-1):
                x=h[0];put(x*2);o[0]=o[0]+x*-1
                if len(h)==1: raise ValueError('end')
                c=h[1];del h[:2];pile+=[c,0];owe=PEN[c];t^=1
            else:
                x=o[0];put(x*2+1);h[0]=h[0]+x*-1+(-1)
                if len(o)==1: raise ValueError('end')
                c=o[1];del o[:2];pile+=[c,0];owe=PEN[c]   # t stays: t has to pay
        W=H[w];W[-1]=W[-1]+pile[0];W+=pile[1:]
        A,B=W,H[w^1]
    return A,B
class L:  # linear form (c0,c1,..)
    __slots__='v'
    def __init__(s,v): s.v=tuple(v)
    def __add__(s,o): return L([s.v[0]+o,*s.v[1:]]) if isinstance(o,int) else L([a+b for a,b in zip(s.v,o.v)])
    __radd__=__add__
    def __mul__(s,k): return L([a*k for a in s.v])
def series(key,T):
    a,b=key.split('/');P0=[runs(a),runs(b)]
    idx=[(h,i) for h in (0,1) for i in range(0,len(P0[h]),2)]; val=[P0[h][i] for h,i in idx]; k=len(idx)
    S=[list(P0[0]),list(P0[1])]
    for j,(h,i) in enumerate(idx): S[h][i]=L([0]+[int(j==z) for z in range(k)])
    ev=lambda x: x>=0 if isinstance(x,int) else x.v[0]+sum(p*q for p,q in zip(x.v[1:],val))>=0
    R=play(S,T,ev)
    assert [x for x in R[0] if isinstance(x,str)]==[x for x in P0[0] if isinstance(x,str)]
    M=[]
    for j,(h,i) in enumerate(idx):
        r=R[h][i]; r=r if isinstance(r,L) else L([r]+[0]*k); M.append([F(x-(z==j)) for z,x in enumerate(r.v[1:])])
    # kernel
    m=[r[:] for r in M];piv=[];r=0
    for c in range(k):
        p=next((i for i in range(r,k) if m[i][c]!=0),None)
        if p is None: continue
        m[r],m[p]=m[p],m[r]; q=m[r][c]; m[r]=[x/q for x in m[r]]
        for i in range(k):
            if i!=r and m[i][c]!=0: f=m[i][c]; m[i]=[x-f*y for x,y in zip(m[i],m[r])]
        piv.append(c);r+=1
    free=[c for c in range(k) if c not in piv]
    if len(free)!=1: return None
    v=[F(0)]*k; v[free[0]]=F(1)
    for i,c in enumerate(piv): v[c]=-m[i][free[0]]
    d=1
    for x in v: d=d*x.denominator//gcd(d,x.denominator)
    v=[int(x*d) for x in v]; g=0
    for x in v: g=gcd(g,x)
    v=[x//g for x in v]; D=sum(v)
    if D<0: v=[-x for x in v];D=-D
    if D==0 or min(v)<0: return None
    # proof for all t>=0: runs val+t*v ; every decision must hold with constant>=0 and slope>=0
    S=[list(P0[0]),list(P0[1])]
    for j,(h,i) in enumerate(idx): S[h][i]=L([val[j],v[j]])
    def ge(x):
        if isinstance(x,int): return x>=0
        a,b=x.v
        if a>=0 and b>=0: return True
        if a<0 and b<=0: return False
        raise ArithmeticError
    try: Z=play(S,T,ge)
    except ArithmeticError: return None
    f=lambda x: x if isinstance(x,str) else x.v if isinstance(x,L) else (x,0)
    if [[f(x) for x in h] for h in Z]!=[[f(x) for x in h] for h in S]: return None
    return D,tuple(v)
if __name__=='__main__':
    X=sys.argv[1];C={};bad=0;tot=0
    for l in open('sh_'+X):
        n,T,k=l.split();n=int(n);tot+=1;z=series(k,int(T))
        if z is None: bad+=1;continue
        r=(n%z[0],z[0]); 
        if r not in C or C[r][0]>n: C[r]=(n,int(T),k,z[1])
    hi=3000;mn=collections.defaultdict(lambda:10**9);cov=[None]*(hi+1)
    for (r,D),(n,T,k,v) in C.items():
        for x in range(n,hi+1,D):
            if cov[x] is None or cov[x]>D: cov[x]=D
    un=[x for x in range(5,hi+1) if cov[x] is None]
    print(X,'cycles',tot,'without a series',bad,'| series',len(C),'| smallest steps',sorted({d for _,d in C})[:25],'| sizes up to',hi,'not covered:',len(un),un[:45],flush=True)

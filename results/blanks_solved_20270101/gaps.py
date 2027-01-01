"""gaps.py KEYS OUT LO HI : keep the course of play of each cycle, take the numbers of blanks as unknowns (one before each court and one at the end of each hand),
and look for other solutions in whole numbers with LO to HI cards. Inequalities from every trick, equations from the return to the start."""
import sys,numpy as np,random,zlib
from multiprocessing import Pool
from scipy.optimize import milp,LinearConstraint,Bounds
V=dict(J=1,Q=2,K=3,A=4)
class H: # hand: list of [form(vector), court or ''] ; form = numbers of blanks before the court; last entry has court ''
    pass
def parse(s):
    P=[];g=0;out=[]
    for h in s.split('/'):
        t=[];n=0
        for c in h:
            if c=='-':n+=1
            else:t.append((n,c));n=0
        t.append((n,''));out.append(t)
    return out
def system(s,tricks):
    a=parse(s);m=len(a[0])+len(a[1]);x0=[];h=[[],[]];k=0
    for t in (0,1):
        for n,c in a[t]:
            e=np.zeros(m+1,int);e[k]=1;k+=1;x0.append(n);h[t].append([e,c])
    X=np.array(x0+[1]);start=[[(tuple(e),c) for e,c in h[t]] for t in (0,1)];INE=[] # INE: form >= 0
    one=np.zeros(m+1,int);one[m]=1;val=lambda f:int(f@X)
    def ge(f):
        assert val(f)>=0;INE.append(f.copy())
    l=0
    for _ in range(tricks):
        pile=[[np.zeros(m+1,int),'']]
        def put(f):pile[-1][0]=pile[-1][0]+f
        def court(t):
            c=h[t].pop(0)[1];pile[-1][1]=c;pile.append([np.zeros(m+1,int),'']);return c
        # opening: leader l and the other play alternately until a court
        o=l^1;A,ca=h[l][0];B,cb=h[o][0]
        if val(A)<=val(B):
            if not ca:return None
            ge(B-A);f=A
            if not cb and len(h[o])==1:ge(B-A) 
            put(2*f);h[l][0][0]=A-f;h[o][0][0]=B-f;t=l
        else:
            if not cb:return None
            ge(A-B-one);f=B;put(2*f+one);h[l][0][0]=A-f-one;h[o][0][0]=B-f;t=o
        c=court(t);last=t;t^=1
        while 1:
            p=V[c];r,cr=h[t][0]
            if val(r)>=p:
                ge(r-p*one);put(p*one);h[t][0][0]=r-p*one;break
            if not cr:return None
            ge((p-1)*one-r);put(r);h[t][0][0]=r-r;c=court(t);last=t;t^=1
        w=h[last];w[-1][0]=w[-1][0]+pile[0][0];w[-1][1]=pile[0][1]
        for e in pile[1:]:w.append([e[0],e[1]])
        l=last
    if l!=0:return None
    EQ=[]
    for t in (0,1):
        if [c for _,c in h[t]]!=[c for _,c in start[t]]:return None
        for (e,_),(f,_) in zip(h[t],start[t]):EQ.append(e-np.array(f))
    return X[:m],np.array(EQ),np.array(INE),[[c for _,c in start[t]] for t in (0,1)]
def write(x,cs):
    i=0;o=[]
    for t in (0,1):
        s=''
        for c in cs[t]:s+='-'*int(x[i])+c;i+=1
        o.append(s)
    return '/'.join(o)
def one(a):
    s,tr,LO,HI=a
    try:S=system(s,tr)
    except AssertionError:return s,tr,-1,None,None,[]
    if S is None:return s,tr,-2,None,None,[]
    X,EQ,INE,cs=S;m=len(X);nc=sum(c!='' for h in cs for c in h)
    EQ=np.unique(EQ[np.abs(EQ).sum(1)>0],axis=0) if len(EQ) else EQ;INE=np.unique(INE,axis=0);dim=m-(np.linalg.matrix_rank(EQ[:,:m]) if len(EQ) else 0)
    C=[LinearConstraint(INE[:,:m],-INE[:,m],np.inf)]
    if len(EQ):C.append(LinearConstraint(EQ[:,:m],-EQ[:,m],-EQ[:,m]))
    f=lambda c,lo,hi:milp(c,constraints=C+[LinearConstraint(np.ones((1,m)),lo-nc,hi-nc)],integrality=np.ones(m),bounds=Bounds(0,np.inf),options={'time_limit':5})
    lo=f(np.ones(m),0,400);hi=f(-np.ones(m),0,400)
    if lo.x is None:return s,tr,dim,None,None,[]
    a,b=round(lo.x.sum())+nc,round(hi.x.sum())+nc;res=set();rnd=random.Random(zlib.crc32(s.encode()))
    if dim:
        for n in range(max(a,LO),min(b,HI)+1):
            for _ in range(4):
                r=f(np.array([rnd.uniform(-1,1) for _ in range(m)]),n,n)
                if r.x is None:break
                res.add(write(np.round(r.x),cs))
    return s,tr,dim,a,b,sorted(res)
if __name__=='__main__':
    LO,HI=int(sys.argv[3]),int(sys.argv[4]);J=[(l.split()[0],int(l.split()[1]),LO,HI) for l in open(sys.argv[1])];seen={};K=[]
    for j in J: # one cycle for each order of courts and course of play (ranks as penalties)
        k=j[0].replace('-','')
        if seen.setdefault((k,j[1]),0)<3:seen[k,j[1]]+=1;K.append(j)
    import collections;D=collections.Counter();out=open(sys.argv[2],'w')
    with Pool(5) as p:
        for s,tr,d,a,b,r in p.imap_unordered(one,K,20):
            D[tr if tr<19 else 99,d]+=1;print(s,tr,d,a,b,file=out)
            for x in r:print('+',x,file=out)
    print(len(J),'cycles',len(K),'treated');print(sorted(D.items()))

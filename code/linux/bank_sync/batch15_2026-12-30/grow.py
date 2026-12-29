"""grow.py : closure of skeletons under small changes of the blank gaps (up to 3 gaps by 1, or one gap by 2..4), all sizes to 80"""
import itertools,sys,time,multiprocessing as mp
V=dict(J=1,Q=2,K=3,A=4);V['*']=4
def fwd(a,b,t):
    h=[a,b];i=[0,0];tab='';owe=0;last=None;lc=''
    while True:
        if i[t]>=len(h[t]):return None
        c=h[t][i[t]];i[t]+=1;tab+=c
        if c!='-':last=t;lc=c;owe=V[c];t^=1
        elif last is None:
            t^=1
            if len(tab)>60:return None
        else:
            owe-=1
            if not owe:break
    if lc=='*':return None
    r=[h[0][i[0]:],h[1][i[1]:]];r[last]+=tab;return r[0],r[1],last
def cyc(a,b,lim=60):
    """positions if (a,b,0) lies on a cycle"""
    s=(a,b,0);x=s;S=[]
    while len(S)<lim:
        S.append(x);x=fwd(*x)
        if x is None:return None
        if x==s:return S
    return None
def can(S):return min((q[q[2]]+'/'+q[1-q[2]]) for q in S)
def parse(s):
    r=[];g=[]
    for h in s.split('/'):
        c='';k=0
        for x in h:
            if x=='-':k+=1
            else:g.append(k);c+=x;k=0
        g.append(k);r.append(c)
    return r,g
def build(r,g):
    o=[];i=0
    for c in r:
        h=''
        for x in c:h+='-'*g[i]+x;i+=1
        o.append(h+'-'*g[i]);i+=1
    return o
def neigh(s):
    r,g=parse(s);m=len(g);res=set()
    def t(ch):
        h=list(g)
        for i,d in ch:
            h[i]+=d
            if h[i]<0:return
        if not 14<=sum(h)+16<=80:return
        a,b=build(r,h);S=cyc(a,b)
        if S:res.add(can(S))
    for i in range(m):
        for d in (-4,-3,-2,2,3,4):t([(i,d)])
    for j in (1,2,3):
        for idx in itertools.combinations(range(m),j):
            for d in itertools.product((-1,1),repeat=j):t(list(zip(idx,d)))
    return s,res
if __name__=='__main__':
    T=float(sys.argv[2]);t0=time.time();all_=set();q=[]
    for l in open(sys.argv[1]):
        a,b=l.split()[-1].split('/');S=cyc(a,b);assert S,l
        c=can(S)
        if c not in all_:all_.add(c);q.append(c)
    done=0
    with mp.Pool(2) as P:
        while q and time.time()-t0<T:
            batch,q=q[:16],q[16:]
            for s,r in P.imap_unordered(neigh,batch):
                done+=1
                for c in r-all_:all_.add(c);q.append(c)
    import collections
    print(sys.argv[1],'skeletons',len(all_),'expanded',done,'left',len(q),'%.0fs'%(time.time()-t0),dict(sorted(collections.Counter(len(s)-1 for s in all_).items())))
    open(sys.argv[1]+'.grown','w').write('\n'.join(sorted(all_,key=lambda s:(len(s),s)))+'\n')

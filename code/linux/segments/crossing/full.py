"""Every full-pack path sigma -> shift(sigma) through a branching node, up to NMAX cards."""
from graph import *
import time
def cnt(w): return (w.count('J'),w.count('Q'),w.count('K'),w.count('A'),w.count('*'),len(w))
def add(a,b): return tuple(x+y for x,y in zip(a,b))
def okc(c,NMAX): return c[0]<=4 and c[1]<=4 and c[2]<=4 and c[3]<=4 and sum(c[:5])<=16 and c[5]<=NMAX
def run(E,NMAX=78,limit=80):
    CE={s:[(w,cnt(w),t) for w,t in E[s]] for s in E};res=set();t0=time.time();rev=collections.defaultdict(set)
    for s in E:
        for w,c,t in CE[s]:rev[t].add(s)
    for s in E:
        if len(E[s])<2:continue
        tgt=shift(s);can={tgt};st=[tgt]
        while st:
            for y in rev[st.pop()]:
                if y not in can:can.add(y);st.append(y)
        base=cnt(s[0][0]+s[0][1]);stack=[(s,'',base)]
        while stack:
            x,w,c=stack.pop()
            for ww,cc,t in CE[x]:
                c2=add(c,cc)
                if t not in can or not okc(c2,NMAX):continue
                if t==tgt and sum(c2[:5])==16 and c2[0]==4 : res.add(start(s,w+ww))
                stack.append((t,w+ww,c2))
            if time.time()-t0>limit:print('TIME LIMIT',len(res));return res
    return res
def skkey(s):   # smallest trick-start position on the cycle
    r=cyc(s)
    if not r:return None
    x,L=r;b=None
    for _ in range(L):
        if not x[3]:
            k=x[x[2]]+'/'+x[x[2]^1]
            if b is None or k<b:b=k
        x=step(x)
    return b
if __name__=='__main__':
    sks=open(sys.argv[1]).read().split();E=build(sks);P=run(E);K=collections.Counter()
    for s in P:K[skkey(s)]+=1
    bad=K.pop(None,0);old=set(sks)
    print('paths',len(P),'not a cycle',bad,'skeletons',len(K),'in source',len(set(K)&old),'other',len(set(K)-old))
    print('other by size',sorted(collections.Counter(len(k)-1 for k in set(K)-old).items()))
    open(sys.argv[2],'w').write('\n'.join(sorted(K))+'\n')

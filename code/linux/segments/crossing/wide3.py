"""wide3.py SKELS OUT NMAX SECONDS : full-pack paths with the minimum-rank rule applied during the search.
Per piece and lap u<U: how many tape courts '*' take >=1,>=2,>=3 blanks before the reply (all distinct cards within a lap)."""
from graph import *
from full import cnt,add,skkey
from multiprocessing import Pool
import time
U=12
def edges(ch):
    E={}
    for k in ch:
        a,b=k.split('/');r=cyc((a,b,0,'',0));s0,L=r
        for h in (0,1):
            ev,f,per=nodes(s0,L,h);R=len(ev);tk=[]
            s=s0;q=[s0]
            for _ in range(2*L):
                s=step(s);q.append(s)
            for x in range(L):
                s=q[x]
                if s[2]!=h:continue
                t=0
                if s[h][0]=='*':
                    y=x+1
                    while q[y][2]!=h and q[y][h^1][0]=='-':t+=1;y+=1
                tk.append(t)
            pre=[[0],[0],[0]]
            for t in tk:
                for z in range(3):pre[z].append(pre[z][-1]+(t>z))
            S=lambda z,i:(i//R)*pre[z][R]+pre[z][i%R]
            ph=lambda i:i+ev[i%R][3]
            P=sorted(per)
            for x,i in enumerate(P):
                j=P[(x+1)%len(P)];n=(j-i)%R or R;j=i+n
                w=''.join(ev[(i+t)%R][4] for t in range(n));e=(w,per[j%R])
                if e in E.setdefault(per[i],{}):continue
                v=[];a1,b1=i,j
                for u in range(U):
                    v+=[S(z,b1)-S(z,a1) for z in range(3)];a1,b1=ph(a1),ph(b1)
                E[per[i]][e]=tuple(v)
    return E
def fine(c,v):
    if c[0]>4 or c[1]>4 or c[2]>4 or c[3]>4 or c[5]>NM or sum(c[:5])>16:return False
    return max(v[2::3])<=4-c[3] and max(v[1::3])<=8-c[2]-c[3] and max(v[0::3])<=12-c[1]-c[2]-c[3]
def work(s):
    t0=time.time();tgt=shift(s);can={tgt};st=[tgt];res=set();cut=0;n=0
    while st:
        for y in REV[st.pop()]:
            if y not in can:can.add(y);st.append(y)
    stack=[(s,'',cnt(s[0][0]+s[0][1]),(0,)*(3*U))]
    while stack:
        x,w,c,v=stack.pop();n+=1
        for ww,cc,t,vv in CE[x]:
            if t not in can:continue
            c2=add(c,cc);v2=add(v,vv)
            if not fine(c2,v2):continue
            if t==tgt and sum(c2[:5])==16:res.add(start(s,w+ww))
            stack.append((t,w+ww,c2,v2))
        if n%256==0 and time.time()-T0>LIM:cut=1;break
    ks=set();bad=0
    for r in res:
        k=skkey(r)
        if k:ks.add(k)
        else:bad+=1
    return ks,bad,len(res),cut,n,time.time()-t0,s
if __name__=='__main__':
    T0=time.time();NM=int(sys.argv[3]);LIM=float(sys.argv[4])
    sks=sorted({k for f in sys.argv[1].split(',') for k in open(f).read().split()});E=collections.defaultdict(dict)
    with Pool(12) as p:
        for d in p.imap_unordered(edges,[sks[i::200] for i in range(200) if sks[i::200]]):
            for s,v in d.items():E[s].update(v)
    B={s for s in E if len(E[s])>1};CE={}
    for s in B:
        l=set()
        for (w,t),v in E[s].items():
            n=0
            while t not in B and n<5000 and len(w)<=NM:
                (w2,t2),v2=next(iter(E[t].items()));w+=w2;t=t2;v=add(v,v2);n+=1
            if t in B and len(w)<=NM:l.add((w,cnt(w),t,v))
        CE[s]=list(l)
    REV=collections.defaultdict(set)
    for s in CE:
        for e in CE[s]:REV[e[2]].add(s)
    print('skeletons',len(sks),'branching',len(B),'build %.0fs'%(time.time()-T0),flush=True)
    K=set();bad=n=0;cut=[];tot=0
    with Pool(12) as p:
        for a,b,c,d,m,tm,s in p.imap_unordered(work,sorted(B,key=lambda s:-len(CE[s])),chunksize=1):
            K|=a;bad+=b;n+=c;tot+=m
            if d:cut.append((s[0],len(s),len(CE[s]),m))
    old=set(sks)
    print('NMAX',NM,'paths',n,'not a cycle',bad,'skeletons',len(K),'positions',tot,'cut',len(cut),cut[:4],'%.0fs'%(time.time()-T0))
    print('not in source, by size',sorted(collections.Counter(len(k)-1 for k in K-old).items()))
    open(sys.argv[2],'w').write('\n'.join(sorted(K-old))+'\n')

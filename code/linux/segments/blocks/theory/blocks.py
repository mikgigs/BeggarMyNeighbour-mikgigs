"""The block map T of paper 3 and the checks of its algebra. Usage: python3 blocks.py   (block_peaks.txt: all known irreducible periodic blocks, with their peaks)"""
import os
HERE=os.path.dirname(os.path.abspath(__file__))+"/"
import random,sys,collections,math
from multiprocessing import Pool
V={'J':1,'Q':2,'K':3,'A':4}
def rounds(B,maxl=0):
    """play B followed by unreadable cards against J-; list of (cards read, output so far) at every lap end; None if a hand runs out/overruns"""
    tape=list(B);i=0;reg=['J','-'];won=[];ends=[];n=len(B);lead=0
    for _ in range(3000+8*n):
        t=lead;pile=[];owe=0;last=None
        while 1:
            if t==0:
                if i>=n:return ends
                c=tape[i];i+=1
            else:
                if not reg:return ends
                c=reg.pop(0)
            pile.append(c);v=V.get(c)
            if v:last=t;owe=v;t^=1
            elif last is None:t^=1
            else:
                owe-=1
                if owe==0:break
        lead=last
        if last==0:won+=pile
        else:reg+=pile
        if lead==0 and reg==['J','-']:ends.append((i,'-'+''.join(won[:-1])));
        if i==n and lead==0 and reg==['J','-']:return ends
    return ends
def T(B):
    if not B:return ''
    e=rounds(B);return e[-1][1] if e and e[-1][0]==len(B) else None
def period(B,m=2000):
    x=B
    for p in range(1,m):
        x=T(x)
        if x is None:return 0
        if x==B:return p
    return 0
def one(B):
    p=period(B)
    if not p:return B,0,0,0,0
    e=[a for a,_ in rounds(B)][:-1]
    split=[a for a in e if period(B[:a])]
    allseg=1;x=B;irr=1
    for _ in range(p):
        ee=[a for a,_ in rounds(x)]
        if len(ee)>1:allseg=0
        if any(period(x[:a]) for a in ee[:-1]):irr=0
        x=T(x)
    return B,p,len(e)+1,int(not split),allseg*2+irr
def pk1(B):
    tape=list(B);i=0;reg=['J','-'];lead=0;n=len(B);m=2
    while 1:
        t=lead;pile=[];owe=0;last=None
        while 1:
            if t==0:c=tape[i];i+=1
            else:c=reg.pop(0)
            pile.append(c);v=V.get(c)
            if v:last=t;owe=v;t^=1
            elif last is None:t^=1
            else:
                owe-=1
                if owe==0:break
        lead=last
        if last:reg+=pile;m=max(m,len(reg))
        if i==n and lead==0 and reg==['J','-']:return m
def f(B):
    x=B;m=0
    while 1:
        m=max(m,pk1(x));x=T(x)
        if x==B:return B,m
def load():
    return [l.split() for l in open(HERE+"block_peaks.txt")]
if __name__=='__main__':
    D=load();L=[b for b,_ in D]
    with Pool(4) as p:R=p.map(one,L,200);K=dict(p.map(f,L,200))
    print('blocks',len(R),'periodic',sum(r[1]>0 for r in R),'irreducible',sum(r[3] for r in R),'all images read in one lap',sum(r[4]>>1 for r in R))
    print('periods',sorted(collections.Counter(r[1] for r in R).items()))
    print('peaks as listed:',all(K[b]==int(m) for b,m in D),' none from 14 to 16:',not any(14<=m<=16 for m in K.values()))
    pd={r[0]:r[1] for r in R};random.seed(1);bad=0
    for i in range(20000):
        s=[random.choice(L) for _ in range(random.randint(2,5))];w=''.join(s)
        bad+=T(w)!=''.join(map(T,s))
        if i<1500:bad+=period(w)!=math.lcm(*[pd[b] for b in s])
    print('failures of T(BC)=T(B)T(C) and of the period rule on 20,000 products:',bad)
    c=collections.Counter(len(r[0]) for r in R if r[4]>>1);lo,hi=0,1
    for _ in range(100):
        m=(lo+hi)/2
        if sum(v*m**n for n,v in c.items())>1:hi=m
        else:lo=m
    print('growth rate lambda',1/lo)

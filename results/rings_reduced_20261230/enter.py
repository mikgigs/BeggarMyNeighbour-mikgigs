# usage: python3 enter.py NEW_DEALS_REDUCED.txt
# each deal: replay from the rules; must reach the listed cycle's state, and that state must recur
import sys
from multiprocessing import Pool
V={'J':1,'Q':2,'K':3,'A':4}
def step(a,b):
    # a leads; returns (winner hand, other) i.e. next leader first
    h=[a,b];i=[0,0];t=0;pile=[];owe=0;last=None
    while 1:
        if i[t]==len(h[t]):return None
        c=h[t][i[t]];i[t]+=1;pile.append(c);v=V.get(c)
        if v:last=t;owe=v;t^=1
        elif last is None:t^=1
        else:
            owe-=1
            if owe==0:break
    return h[last][i[last]:]+''.join(pile),h[1-last][i[1-last]:]
def one(x):
    key,ds=x;s=tuple(key.split('/'));cyc=set();q=s
    while q not in cyc:
        cyc.add(q);q=step(*q)
        if q is None or len(cyc)>5000:return (key,'nocycle',len(ds))
    if q!=s:return (key,'keynotoncycle',len(ds))
    bad=0
    for d in ds:
        a,b=d.split('/')
        if len(a)!=len(b) or sorted(a+b)!=sorted(key.replace('/','')):bad+=1;continue
        q=(a,b);n=0
        while q is not None and q not in cyc and n<200000:q=step(*q);n+=1
        if q is None or q not in cyc:bad+=1
    return (key,bad,len(ds))
if __name__=='__main__':
    G=[];
    for l in open(sys.argv[1]):
        l=l.rstrip('\n')
        if l[:1]=='#':
            if ' cycle ' in l:G.append((l.split(' cycle ')[1].split()[0],[]))
        elif l:G[-1][1].append(l)
    with Pool(5) as p:R=p.map(one,G,20)
    print('cycles',len(R),'with deals',sum(r[2]>0 for r in R),'deals',sum(r[2] for r in R),'failures',[r for r in R if r[1]!=0][:5],sum(r[1]!=0 for r in R))

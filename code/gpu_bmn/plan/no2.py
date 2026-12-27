"""Loops of a sample by smallest hand: tricks, closest to even, junction hands, last courts, most blanks paid. Usage: no2.py HITS"""
import sys,collections
from collections import deque
sys.path.insert(0,"gpu_bmn")
import process_skeleton as ps
cyc={}
for l in open(sys.argv[1]):
    r=l.split()
    if len(r)<2: continue
    x,y=ps.real_deck(r[1]).split('/');st=ps.loop_of((x,y,0))
    if st: cyc.setdefault(min(ps.norm(s) for s in st),(st,r[1]))
def stats(st):
    ends=collections.Counter();paid=collections.Counter();piles=[]
    for a,b,p in st:
        H=(deque(a),deque(b));battle,to=False,1;k=0;last=None;n=0
        while to>0:
            c=H[p].popleft();n+=1
            if c=='-':
                if battle:
                    to-=1;k+=1;paid[last]=max(paid[last],k)
                else:p^=1
            else:battle,to=True,ps.PEN[c];last=c;k=0;p^=1
        ends[last]+=1;piles.append(n)
    return ends,paid,piles
g=collections.defaultdict(list)
for st,d in cyc.values():
    g[min(min(len(s[0]),len(s[1])) for s in st)].append((st,d))
for m,v in sorted(g.items()):
    tr=collections.Counter(len(s) for s,_ in v)
    close=collections.Counter(max(min(len(q[0]),len(q[1])) for q in s) for s,_ in v)
    e=collections.Counter();mx=collections.Counter();pmax=0
    for s,_ in v:
        a,b,pl=stats(s);e.update(a);pmax=max(pmax,max(pl))
        for k,x in b.items(): mx[k]=max(mx[k],x)
    hands=collections.Counter()
    for s,_ in v:
        for q in s:
            if min(len(q[0]),len(q[1]))==m:
                big=0 if len(q[0])>m else 1
                hands[q[1-big]]+=1
    tot=sum(e.values())
    print(f"smallest {m}: cycles {len(v)}, tricks {sorted(tr.items())[:9]}, closest {sorted(close.items())}, last court J {e['J']*100//tot}% Q {e['Q']*100//tot}% K {e['K']*100//tot}% A {e['A']*100//tot}%, most paid {dict(mx)}, largest pile {pmax}, hands {hands.most_common(3)}")
    print("   e.g.",v[0][1])

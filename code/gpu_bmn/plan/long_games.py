"""Split long finite 52-card games at their 2-card hands and list block words not in the alphabet.

Usage: long_games.py N
"""
import collections, sys
from collections import deque
PEN={"-":0,"J":1,"Q":2,"K":3,"A":4}
C={"J":"J","Q":"Q","K":"H","A":"H"}
N=int(sys.argv[1])
alpha={tuple(l.split()) for l in open("gpu_bmn/alphabet_all.txt")}
a52={tuple(l.split()) for l in open("gpu_bmn/alphabet_52.txt")}
rows=[]
for line in open("my_list.txt"):
    f=line.split()
    if len(f)>=3 and len(f[-1])==52: rows.append((int(f[0]),f[-1][:26]+"/"+f[-1][26:]))
rows.sort(reverse=True)
rows=rows[:N]
print("games",len(rows),"turns",rows[0][0],"to",rows[-1][0])
jw=collections.Counter();other=collections.Counter();good=collections.Counter();hands=collections.Counter();lead=collections.Counter();best={};ntr=0;no2=0;junc=[]
for turns,d in rows:
    x,y=d.split("/")
    H=(deque(x),deque(y));p=0;prev=0
    start=None;word=[];peak=0;count=0;ended=False
    while True:
        s=min(len(H[0]),len(H[1]))
        if s==2:
            big=0 if len(H[0])>2 else 1
            hand="".join(H[1-big]);hands[hand]+=1;lead[p==big]+=1;count+=1
            if start is not None and word:
                w=("".join(c[0] for c in word),"".join(c[1] for c in word))
                (jw if hand0=="J-" and hand=="J-" else other)[w]+=1
                if w not in best or peak>best[w]: best[w]=peak
            start=True;word=[];peak=0;hand0=hand
        if s==0: break
        pile=[];battle,to=False,1;last=None;q=p;dead=False
        while to>0:
            if not H[q]: dead=True;break
            c=H[q].popleft();pile.append(c)
            if c=="-":
                if battle: to-=1
                else:q^=1
            else: battle,to=True,PEN[c];last=c;q^=1
        if dead: break
        w=q^1
        word.append((str(int(w!=prev)),C[last]));prev=w
        H[w].extend(pile);p=w;ntr+=1
        peak=max(peak,min(len(H[0]),len(H[1])))
    if count==0:no2+=1
print("tricks played",ntr,"games with no 2-card hand",no2)
print("2-card hands",hands.most_common(8),"big leads",dict(lead))
tot=sum(jw.values())
print("blocks between J- hands",tot,"distinct words",len(jw),"in alphabet_52",sum(v for k,v in jw.items() if k in a52),"in alphabet_all",sum(v for k,v in jw.items() if k in alpha))
nw=[(k,v) for k,v in jw.items() if k not in alpha]
print("not in alphabet: occurrences",sum(v for k,v in nw),"distinct",len(nw))
nw.sort(key=lambda z:-z[1])
for (c,k),v in nw[:14]: print(f"  {v} {c} {k} peak hand {best[(c,k)]}")
print("reaching hand 18+:")
hi=[(k,v) for k,v in nw if best[k]>=18]
print("  distinct",len(hi),"occurrences",sum(v for k,v in hi),"length",sorted(collections.Counter(len(k[0]) for k,v in hi).items())[:16])
for (c,k),v in sorted(hi,key=lambda z:-z[1])[:12]: print(f"  {v} {c} {k} peak {best[(c,k)]}")
open("gpu_bmn/plan/long_new_words.txt","w").write("".join(f"{v} {best[(c,k)]} {c} {k}\n" for (c,k),v in sorted(nw,key=lambda z:-z[1])))

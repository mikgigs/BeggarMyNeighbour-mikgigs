from graph import *
sks=open('sk105.txt').read().split();E=build(sks)
print('sigma nodes',len(E),'edges',sum(map(len,E.values())),'branching nodes',sum(len(v)>1 for v in E.values()))
print('sigma by period',sorted(collections.Counter(map(len,E)).items())[:20])
for s in sorted((s for s in E if len(E[s])>1),key=lambda s:(len(s),-len(E[s])))[:6]:
    print('d',len(s),'state',s[0],'edges',len(E[s]),'loops',sum(e[1]==s for e in E[s]),[e[0] for e in list(E[s])[:5]])
random.seed(1);ok=bad=0;okC=badC=0;multi=0;t=[]
B=[s for s in E if len(E[s])>1]
while ok+bad<3000:
    s=random.choice(B);x=s;w='';src=[];tgt=shift(s);n=random.randint(1,5)
    for _ in range(400):
        e=random.choice(list(E[x]));w+=e[0];src.append(E[x][e]);x=e[1]
        if x==tgt:
            n-=1
            if n<=0:break
    if x!=tgt or len(w)>400:continue
    if set.intersection(*src):continue     # only splices that use pieces of no single source
    multi+=1;r=cyc(start(s,w))
    if r:ok+=1
    else:bad+=1;t.append((s[0],w))
    u=list(w);random.shuffle(u);k=random.randint(1,len(w)-1)
    r=cyc(start(s,w[k:]+w[:k])) if k else None   # control: same cards, cut at the wrong place
    okC+=bool(r);badC+=not r
print('spliced: cycles',ok,'end',bad,'| control (rotated word): cycles',okC,'end',badC);print(t[:3])

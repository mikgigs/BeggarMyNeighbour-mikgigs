import sys,collections
from graph import cyc,nodes
G=collections.defaultdict(set);tot=collections.Counter()
for k in open('skeletons_long_hands_check.txt').read().split():
    r=cyc((*k.split('/'),0,'',0))
    for h in (0,1):
        ev,f,per=nodes(r[0],r[1],h);seen=set()
        phi=lambda i:i+ev[i%len(ev)][3]
        for i,s in per.items():
            # orbit under phi = same boundary, other laps
            G[tuple(s)].add((k,h,i))
            tot[k,h]+=1
        ln=[len(s) for s in per.values()];mn=min(len(q[0])+len(q[1]) for s in per.values() for q in s)
        within=collections.Counter(tuple(s) for s in per.values())
        print(len(k)-1,k[:34],'hand',h,'boundaries',len(per),'laps per boundary',min(ln),max(ln),'smallest state',mn,'most repeats of one sequence',max(within.values()))
cross=sum(1 for v in G.values() if len({x[0] for x in v})>1);print('sequences',len(G),'shared by two skeletons',cross)
pairs=collections.Counter()
for v in G.values():
    K=sorted({x[0] for x in v})
    for i in range(len(K)):
        for j in range(i+1,len(K)):pairs[len(K[i])-1,K[i][:30],len(K[j])-1,K[j][:30]]+=1
for p,c in pairs.most_common(40):print(c,p)

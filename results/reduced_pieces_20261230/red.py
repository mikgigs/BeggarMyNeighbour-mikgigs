"""rings of >=2 pieces at one constant state for every pack of the bank that is not the full pack; count by pack, size"""
import collections,sys
NM=int(sys.argv[1]);G=collections.defaultdict(set)
PK={l.split()[0] for l in open('packs.txt')};PK={tuple(p.count(c) for c in 'JQKA'):p for p in PK};PK.pop((4,4,4,4),None)
bysum=collections.defaultdict(list)
for p in PK:bysum[sum(p)].append(p)
def sg(w,n):
    d=[int(k) for a,k in zip(w,n) if a=='*'];return (w.count('-'),w.count('J'),w.count('Q'),w.count('K'),w.count('A'),len(d),sum(x>1 for x in d),sum(x>2 for x in d),sum(x>3 for x in d))
def fits(c,p):return c[1]<=p[0] and c[2]<=p[1] and c[3]<=p[2] and c[4]<=p[3] and c[8]<=p[3]-c[4] and c[7]<=p[2]+p[3]-c[3]-c[4] and c[6]<=p[1]+p[2]+p[3]-c[2]-c[3]-c[4]
for l in open('pfull'):
    f=l.split();G[f[1],f[2]].add((f[3],f[4]))
add=lambda a,c:tuple(x+y for x,y in zip(a,c))
T=collections.Counter();st_=collections.Counter();out=open('red.sets','w')
for (o,p),ps in sorted(G.items()):
    o2,p2=o.replace('.',''),p.replace('.','');b=sg(o2+p2,'1'*len(o2+p2));S=collections.defaultdict(list)
    for w,n in ps:S[sg(w,n)].append(w)
    K=sorted(S);st=[(b,0,())]
    while st:
        c,i,ch=st.pop();t=sum(c[1:6])
        if len(ch)>=1:
            for q in bysum[t]:
                if fits(c,q):T[PK[q],c[0]+t]+=1;st_[o,p]+=1;out.write(repr((o,p,PK[q],c[0]+t,ch))+'\n')
        for j in range(i,len(K)):
            c2=add(c,K[j])
            if c2[0]+sum(c2[1:6])<=NM and max(c2[1:5])<=4 and sum(c2[1:6])<16:st.append((c2,j,ch+(K[j],)))
print('signature sets',sum(T.values()),'packs',len({k[0] for k in T}));print('by state',st_.most_common(12))
z=collections.Counter()
for (q,n),v in T.items():z[n]+=v
print('by size',sorted(z.items()))

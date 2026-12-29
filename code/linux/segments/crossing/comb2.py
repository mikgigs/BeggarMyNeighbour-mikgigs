"""comb2.py PIECES OUT NMAX: rings of >=2 pieces at one constant sigma with 4 J, 4 Q, 4 K, 4 A and the minimum-rank rule"""
import sys,collections,itertools
NM=int(sys.argv[3]);G=collections.defaultdict(set)
def sg(w,n):  # blanks, J,Q,K,A fixed, open, open need>=2,>=3,>=4
    d=[int(k) for a,k in zip(w,n) if a=='*'];return (w.count('-'),w.count('J'),w.count('Q'),w.count('K'),w.count('A'),len(d),sum(x>1 for x in d),sum(x>2 for x in d),sum(x>3 for x in d))
def ok(c):return c[0]+sum(c[1:6])<=NM and max(c[1:5])<=4 and sum(c[1:6])<=16 and c[8]<=4-c[4] and c[7]<=8-c[3]-c[4] and c[6]<=12-c[2]-c[3]-c[4]
for f in sys.argv[1].split(','):
    for l in open(f):
        f_=l.split()
        if f_[0]=='P':G[f_[1],f_[2]].add((f_[3],f_[4]))
out=open(sys.argv[2],'w');rep=collections.Counter();big=[]
for (o,p),ps in sorted(G.items()):
    if (o,p)==('-','-J'):continue
    o2,p2=o.replace('.',''),p.replace('.','');b=sg(o2+p2,'1'*len(o2+p2));S=collections.defaultdict(list)
    for w,n in ps:S[sg(w,n)].append(w)
    K=sorted(S);add=lambda a,c:tuple(x+y for x,y in zip(a,c));sols=[];st=[(b,0,())]
    while st:
        c,i,ch=st.pop()
        if sum(c[1:6])==16 and len(ch)>=2:sols.append((c,ch))
        for j in range(i,len(K)):
            c2=add(c,K[j])
            if ok(c2):st.append((c2,j,ch+(K[j],)))
    even=0
    for c,ch in sols:
        N=c[0]+16;rep[N]+=1;even+=N%2==0
        for q in {x for x in itertools.permutations(ch) if x[0]==min(x)}:
            for ws in itertools.product(*[S[k] for k in q]):out.write(f'{o} {p} {N} {"|".join(ws)}\n')
    print(f'{o:8} {p:8} pieces {len(ps):5}  full-pack signature sets {len(sols):5}  even {even}')
print('by size',sorted(rep.items()))

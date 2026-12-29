import collections,sys
old={l.split('\t')[1] for l in open('fr_old.txt')}
sk={}
for l in open(sys.argv[1]):
    k,f,n=l.rstrip('\n').split('\t');sk[k]=(f,int(n))
F=collections.defaultdict(lambda:[0,set(),set(),collections.Counter()]);G=collections.defaultdict(lambda:[0,set(),set(),set(),collections.Counter(),set()])
for l in open(sys.argv[2]):
    x=l.split();f,n=sk[x[4]];r=F[f];r[0]+=1;r[1].add(x[4]);r[2].add(x[5]);r[3][int(x[0])]+=1
    q=G[f.split(' ')[0]];q[0]+=1;q[1].add(x[4]);q[2].add(x[5]);q[3].add(f);q[4][n]+=1;q[5].add(int(x[0]))
print('frames',len(F),'already known',len(set(F)&old))
for s,q in sorted(G.items(),key=lambda x:min(x[1][5])):print(s,'cycles',q[0],'skeletons',len(q[1]),'patterns',len(q[2]),'frames',len(q[3]),'pieces per cycle',dict(sorted(q[4].items())),'sizes',min(q[5]),max(q[5]))
ps=collections.Counter(p for f in F for p in f.split(' ',1)[1].split(' + '));print('distinct pieces',len(ps),ps.most_common(6))
for f,r in sorted(F.items(),key=lambda x:(min(x[1][3]),x[0]))[:8]:print('  ',f,'| cycles',r[0],'patterns',len(r[2]),'sizes',min(r[3]),'-',max(r[3]))
with open(sys.argv[3],'w') as o:
    o.write('# frame (short hand: other hand:pile, then the pieces)\tcycles\tskeletons\tpatterns\tcycles by size\n')
    for f,r in sorted(F.items(),key=lambda x:(min(x[1][3]),x[0])):o.write(f"{f}\t{r[0]}\t{len(r[1])}\t{len(r[2])}\t{','.join(f'{a}:{b}' for a,b in sorted(r[3].items()))}\n")

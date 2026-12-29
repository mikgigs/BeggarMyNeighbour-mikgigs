import collections,sys
O=collections.defaultdict(set);tot=set()
for l in open(sys.argv[1]):
    f=l.split();O[f[0]].add(f[1]);tot.add(f[1])
par={k:k for k in tot}
def F(x):
    while par[x]!=x: par[x]=par[par[x]];x=par[x]
    return x
sh=[s for s in O.values() if len(s)>1]
for s in sh:
    s=iter(s);a=F(next(s))
    for b in s: par[F(b)]=a
C=collections.Counter(F(k) for k in tot)
print(sys.argv[1],'cycles',len(tot),'orbit ids',len(O),'shared ids',len(sh),'cycles sharing',len(set().union(*sh)) if sh else 0)
print('components',len(C),'singletons',sum(v==1 for v in C.values()),'largest',C.most_common(8))

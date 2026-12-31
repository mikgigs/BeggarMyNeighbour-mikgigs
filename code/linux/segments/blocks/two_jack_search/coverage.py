# which orders of a two-Jack piece can complete 52 cards with one known one-Jack block, and were all of them searched far enough?
import collections,gzip,itertools,os
os.chdir(os.path.dirname(os.path.abspath(__file__)))
R='JQKA';mn={}
for l in gzip.open('blocks_known.txt.gz','rt'):
    w=l.split()[-1];c=[x for x in w if x!='-']
    if c.count('J')!=1:continue
    st=c.count('*');b=w.count('-')
    for f in itertools.combinations_with_replacement('QKA',st):
        v=tuple(c.count(r)+f.count(r) for r in 'QKA')
        if max(v)<=4 and b<mn.get(v,99):mn[v]=b
need={}
for v,b in mn.items():
    p=tuple(4-x for x in v);k=2+sum(p)
    need[p]=34-b
done=collections.defaultdict(int)
for l in gzip.open('orders_searched.txt.gz','rt'):
    w,b,n=l.split()
    done[w]=max(done[w],int(b))
star=[w for w in done if '*' in w];S=collections.defaultdict(list)
for w in star:S[len(w)].append(w)
print('starred orders',len(star))
def perms(p,k):
    L='Q'*p[0]+'K'*p[1]+'A'*p[2]+'J'
    def g(c,pre):
        if not any(c.values()):yield pre+'J';return
        for x in c:
            if c[x]:
                c[x]-=1;yield from g(c,pre+x);c[x]+=1
    yield from g(collections.Counter(L),'')
tot=collections.Counter();mis=collections.Counter();ex={}
import re
idx=collections.defaultdict(set)
for w in star:idx[tuple(i for i,x in enumerate(w) if x=='*'),len(w)].add(w)
for p,B in sorted(need.items()):
    k=2+sum(p)
    if B<0 or k>11 or k<2:continue
    for w in perms(p,k):
        tot[k]+=1
        if done.get(w,-1)>=B:continue
        ok=False
        for (pos,L),ws in idx.items():
            if L!=k:continue
            u=list(w)
            if any(u[i]=='J' for i in pos):continue
            for i in pos:u[i]='*'
            u=''.join(u)
            if u in ws and done[u]>=B:ok=True;break
        if not ok:mis[k]+=1;ex.setdefault(k,(w,B,done.get(w)))
print('needed',dict(tot));print('not covered',dict(mis),ex)
print('contents',{2+sum(p):sum(1 for q in need if sum(q)==sum(p)) for p in need})

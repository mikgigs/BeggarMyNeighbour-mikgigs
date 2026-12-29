"""per skeleton: minimum rank of every free court = max blanks taken before the reply + 1; prints 'skeleton mins' if a full-pack filling exists, else counts it as impossible"""
import sys,collections
from multiprocessing import Pool
PEN={'J':1,'Q':2,'K':3,'A':4,'*':99}
def mins(k):
    a,b=k.split('/');w=a+b;H=[list(range(len(a))),list(range(len(a),len(w)))];p=0;pile=[];to=0;cur=None;paid=0;m={i:1 for i in range(len(w)) if w[i]=='*'};first=(tuple(H[0]),tuple(H[1]),0)
    # card identities return only after several periods: stop when they do, or at the cap (then None)
    for n in range(3000000):
        i=H[p].pop(0);pile.append(i);c=w[i]
        if c=='-':
            if not to:p^=1
            else:
                to-=1;paid+=1
                if cur is not None:m[cur]=max(m[cur],paid+1)
                if not to:
                    H[p^1]+=pile;pile=[];p^=1;cur=None
        else:
            to=PEN[c];p^=1;paid=0;cur=i if c=='*' else None
        if not pile and (tuple(H[0]),tuple(H[1]),p)==first:return k,m
    return k,None
def ok(k,m):
    need=[4-k.count(c) for c in 'JQKA'];v=sorted(m.values(),reverse=True)
    for r in (4,3,2):
        if sum(x>=r for x in v)>sum(need[r-1:]):return False
    return max(v,default=0)<=4
if __name__=='__main__':
    n=collections.Counter()
    with Pool(8) as p, open(sys.argv[2],'w') as o:
        for k,m in p.imap_unordered(mins,open(sys.argv[1]).read().split(),chunksize=20):
            s=len(k)-1
            if m is None:n[s,'cap']+=1
            elif ok(k,m):n[s,'possible']+=1;o.write(k+' '+','.join(map(str,m.values()))+'\n')
            else:n[s,'impossible']+=1
    print(sys.argv[1],sorted(n.items()))

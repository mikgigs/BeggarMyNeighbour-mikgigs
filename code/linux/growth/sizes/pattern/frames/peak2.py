import collections
exec(open('ceil_s.py').read().split('def one')[0])
from multiprocessing import Pool
R=[l.rstrip('\n').split('\t') for l in open('ceil_s.tsv')]
def one(x):
    n,s,p,r,m=x
    if int(m)<0: return None
    st=cyc(s); L=len(st); sm=[min(len(a),len(b)) for a,b,q in st]; i=max(range(L),key=lambda k:sm[k])
    run=[sm[i]]; k=i
    while sm[(k-1)%L]<sm[k%L] and len(run)<L: k-=1; run.append(sm[k%L])
    a,b,q=st[i]; small=a if len(a)<=len(b) else b; big=b if small is a else a
    # bigger hand at the start of the climb
    a0,b0,_=st[k%L]; big0=a0 if len(a0)>=len(b0) else b0
    return p,int(n),int(m),r=='True',tuple(reversed(run)),''.join(c for c in small if c!='-'),big0[:12]
out=[]
with Pool(10) as pool:
    for y in pool.imap_unordered(one,R):
        if y: out.append(y)
fr=collections.defaultdict(set); ladders=collections.Counter(); smallcourts=collections.Counter()
for p,n,m,r,run,sc,b0 in out:
    fr[frame_of(p)].add(m); ladders[run]+=1; smallcourts[sc]+=1
print('frames with constant M:',sum(len(v)==1 for v in fr.values()),'of',len(fr))
print('frames with M varying:',{f:sorted(v) for f,v in fr.items() if len(v)>1})
print('most common climbs to the peak (smaller-hand sizes):'); [print('  ',c,k) for k,c in ladders.most_common(12)]
print('courts held by the smaller hand at its peak:',smallcourts.most_common(10))

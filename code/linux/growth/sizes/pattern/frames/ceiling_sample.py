import sys, collections, glob, itertools, random
exec(open('why_frame.py').read().split('def cyc')[0])
from multiprocessing import Pool
def cyc(s):
    w = collections.Counter(c for c in s if c in 'JQKA'); rest = ''.join(r * (4 - w[r]) for r in 'JQKA')
    for i, perm in enumerate(itertools.permutations(rest)):
        if i > 3000: break
        it = iter(perm); t = ''.join(next(it) if c == '*' else c for c in s); a, b = t.split('/')
        st = ps.loop_of((a, b, 0))
        if st and (a, b, 0) in st: return st
    return None
def one(x):
    n,s,p,r=x; st=cyc(s)
    return x, (max(min(len(t[0]),len(t[1])) for t in st) if st else -1)
by=collections.defaultdict(list)
for f in glob.glob(S+'cenwin/skel_n*.tsv'):
    n=int(f.rsplit('_n',1)[1][:-4])
    if n%2: continue
    for l in open(f):
        s,p,c,r=l.rstrip('\n').split('\t'); by[p].append((n,s,p,int(r)>0))
random.seed(1); todo=[]
for p,v in by.items():
    rr=[x for x in v if x[3]]; nn=[x for x in v if not x[3]]
    todo+=random.sample(rr,min(8,len(rr)))+random.sample(nn,min(15,len(nn)))
print(len(by),'patterns,',len(todo),'skeletons',flush=True)
f=open('ceil_s.tsv','w')
with Pool(10) as pool:
    for i,(x,m) in enumerate(pool.imap_unordered(one,todo)):
        f.write('\t'.join(map(str,x+(m,)))+'\n'); f.flush()
        if i%200==0: print(i,flush=True)
print('done',flush=True)

# pick.py N : up to N shapes (blank runs collapsed) for every number of tricks, spread over sizes
import sys,glob,re,collections,zlib
N=int(sys.argv[1]);D=collections.defaultdict(dict)
for fn in glob.glob('full.??????'):
    for l in open(fn):
        k,n,t,r=l.split()
        h=zlib.crc32(k.encode())
        d=D[t]
        q=(re.sub('-+','-',k))
        if len(d)<20*N or h<2**32*20*N/ (3e6): d[q]=(h,k,n)
for t in D:
    by=collections.defaultdict(list)
    for h,k,n in D[t].values():by[n].append((h,k))
    L=sorted((i,h,k) for n in by for i,(h,k) in enumerate(sorted(by[n])))
    for i,h,k in L[:N]:print(k,t)

import sys
from graph import *
from full import skkey
K={};bad=0
for l in open(sys.argv[1]):
    o,p,N,w=l.split();o=o.replace('.','');p=p.replace('.','');to=0
    for c in p:to=PEN[c] if c!='-' else (to-1 if to else 0)
    k=skkey((w.replace('|',''),o,0,p,to))
    if k:K.setdefault(k,l.strip())
    else:bad+=1
print('rings',sum(1 for _ in open(sys.argv[1])),'not a cycle',bad,'skeletons',len(K))
open(sys.argv[2],'w').write('\n'.join(K)+'\n');open(sys.argv[2]+'.src','w').write('\n'.join(k+' '+v for k,v in K.items())+'\n')

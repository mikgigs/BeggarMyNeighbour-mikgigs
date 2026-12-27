import sys
from collections import Counter, deque
from cyc import load, analyse, trick, state
from word import minper
def isrot(a,b):
    return len(a)==len(b) and (a=='' or b in a+a)
out=Counter(); ex=[]
for r in load(sys.argv[1]):
    a=analyse(r); p=minper(a['tricks'],False)
    if p==a['T']: continue
    s=r['P']+r['Q']; rank=list(s); n=len(s)
    h=[deque(range(len(r['P']))),deque(range(len(r['P']),n))]; lead=r['lead']
    s0=state(h,rank,lead)
    for _ in range(p):
        w,_=trick(h,rank,lead); lead=w
    s1=state(h,rank,lead)
    same_sizes = (len(s0[0]),len(s0[1]))==(len(s1[0]),len(s1[1]))
    rot = isrot(s0[0],s1[0]) and isrot(s0[1],s1[1])
    # count positions that differ
    diff = sum(x!=y for x,y in zip(s0[0]+s0[1], s1[0]+s1[1])) if same_sizes else -1
    key=(r['label'].split('_')[0], same_sizes, rot)
    out[key]+=1
    if r['label']=='full:4_JQKA_52' and len(ex)<4 and a['T']//p>=3: ex.append((a['T'],p,s0,s1,diff))
for k,v in sorted(out.items()): print(k,v)
for e in ex:
    print('\nT',e[0],'unit',e[1],'positions differing',e[4]); print('  start',e[2][0],'/',e[2][1]); print('  after',e[3][0],'/',e[3][1])

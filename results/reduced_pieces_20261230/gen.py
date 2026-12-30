"""rings -> start position between tricks with '*' + leftover ranks. out: skeletonstart left(pack) pack N"""
from ringlib import *
import sys
PEN={'J':1,'Q':2,'K':3,'A':4,'*':99}
def start(tape,o,p):
    H=[tape,o];pile=p;to=0;t=0
    for c in p:to=PEN[c] if c!='-' else (to-1 if to else 0)
    while pile:
        if not H[t]:return None
        c=H[t][0];H[t]=H[t][1:];pile+=c
        if c=='-':
            if not to:t^=1
            else:
                to-=1
                if not to:w=t^1;H[w]+=pile;pile='';t=w
        else:to=PEN[c];t^=1
    return H[t]+'/'+H[t^1]
if __name__=='__main__':
    G=load();out=open('rings.txt','w');n=bad=0;seen=set()
    for l in open('red.sets'):
        o,p,q,N,ch=ast.literal_eval(l);o2,p2=o.replace('.',''),p.replace('.','')
        for x in neck(ch):
            for ws in itertools.product(*[G[o,p][k] for k in x]):
                w=''.join(a for a,_ in ws);nd=''.join(b for _,b in ws);s=start(w,o2,p2)
                if s is None:bad+=1;continue
                left=''.join(r*(q.count(r)-s.count(r)) for r in 'JQKA')
                if len(left)!=s.count('*'):bad+=1;continue
                if (s,q) in seen:continue
                seen.add((s,q));out.write(f'{s} {left or "."} {q} {o} {p}\n');n+=1
    print('rings',n,'bad',bad)

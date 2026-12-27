"""Block words in swap-search loops that are not in the alphabet, and how close their hands come to even.

Usage: new_words.py KEPT_FILE OUT_ALPHABET
"""
import collections, sys
sys.path.insert(0,"gpu_bmn"); sys.path.insert(0,"gpu_bmn/plan")
import process_skeleton as ps
from reach_analysis import info
alpha={tuple(l.split()) for l in open("gpu_bmn/alphabet_all.txt")}
def words(st):
    I=info(st);n=len(st)
    ch=[int(I[i][0]!=I[i-1][0]) for i in range(n)]
    j=[i for i in range(n) if min(len(st[i][0]),len(st[i][1]))==2]
    if not j: return None
    out=[]
    for k,s in enumerate(j):
        e=j[(k+1)%len(j)]
        idx=[(s+m)%n for m in range(((e-s-1)%n)+1)]
        out.append(("".join(str(ch[i]) for i in idx),"".join(I[i][1] for i in idx)))
    return out
even=odd=0
cyc={}
for line in open(sys.argv[1]):
    r=line.split()
    if not r: continue
    x,y=r[0].split('/')
    if len(x)==len(y): even+=1
    st=ps.loop_of((x,y,0))
    if st: cyc.setdefault(min(ps.norm(s) for s in st),st)
print("kept",even,"at 26/26; exact cycles",len(cyc),"by tricks",sorted(collections.Counter(len(s) for s in cyc.values()).items())[:24])
print("closest hand",sorted(collections.Counter(max(min(len(s[0]),len(s[1])) for s in st) for st in cyc.values()).items()))
nw=collections.Counter();no2=0;small=collections.Counter()
for st in cyc.values():
    small[min(min(len(s[0]),len(s[1])) for s in st)]+=1
    w=words(st)
    if w is None: no2+=1; continue
    for x in w:
        if x not in alpha: nw[x]+=1
print("smallest hand",sorted(small.items()),"no 2-card hand",no2)
print("new block words",len(nw),"longest list:",[(k[0],k[1],v) for k,v in nw.most_common(20)])
open(sys.argv[2],"w").write("".join(f"{a} {b}\n" for a,b in nw))

"""Sample check: do its loops fit the block rules, and how many decks are new? Usage: t9_check.py SIZE"""
import sys,collections
sys.path.insert(0,"gpu_bmn");sys.path.insert(0,"gpu_bmn/plan")
import process_skeleton as ps
from reach_analysis import info
size=sys.argv[1]
alpha={tuple(l.split()) for l in open("gpu_bmn/alphabet_all.txt")}
small=collections.Counter();cyc={};lead=collections.Counter();nw=collections.Counter();hands=collections.Counter();decks=set()
for l in open(f"gpu_bmn/plan/t9_{size}.infinite.txt"):
    r=l.split()
    if len(r)<2: continue
    decks.add(r[1]);x,y=ps.real_deck(r[1]).split('/');st=ps.loop_of((x,y,0))
    if st: cyc.setdefault(min(ps.norm(s) for s in st),st)
ex=None
for st in cyc.values():
    m=min(min(len(s[0]),len(s[1])) for s in st); small[m]+=1
    if m!=2:
        ex=ex or st; continue
    for s in st:
        if min(len(s[0]),len(s[1]))==2:
            big=0 if len(s[0])>2 else 1
            hands[s[1-big]]+=1;lead[s[2]==big]+=1
    I=info(st);n=len(st);ch=[int(I[i][0]!=I[i-1][0]) for i in range(n)]
    j=[i for i in range(n) if min(len(st[i][0]),len(st[i][1]))==2]
    for k,s in enumerate(j):
        e=j[(k+1)%len(j)];idx=[(s+q)%n for q in range(((e-s-1)%n)+1)]
        w=("".join(str(ch[i]) for i in idx),"".join(I[i][1] for i in idx))
        if w not in alpha: nw[w]+=1
m=set()
for l in open("ALL_INFINITE_DECKS_MASTER.txt",encoding="utf-8"):
    f=l.split()
    if f[:2]==["4",size]: m.add(f[3])
print(f"size {size}: decks {len(decks)}, in master {len(decks&m)}, not {len(decks-m)}; cycles {len(cyc)}, tricks {sorted(collections.Counter(len(s) for s in cyc.values()).items())[:12]}")
print(" smallest hand",sorted(small.items())," 2-card hands",hands.most_common(5)," big leads",dict(lead))
print(" new words",len(nw),nw.most_common(6))
if ex: print(" no 2-card hand e.g.",len(ex),ex[0][0]+"/"+ex[0][1],ex[0][2])

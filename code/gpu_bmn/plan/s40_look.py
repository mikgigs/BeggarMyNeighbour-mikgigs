import sys,collections,random
sys.path.insert(0,"gpu_bmn")
import process_skeleton as ps
T=str.maketrans("QKA","XXX")
rows=[l.split()[0] for l in open("gpu_bmn/plan/s40.infinite.txt") if l.strip()]
print("hits",len(rows),"distinct layouts by court places",len({r.translate(T) for r in rows}))
c={}
for d in rows:
    x,y=d.split('/');st=ps.loop_of((x,y,0))
    if st: c.setdefault(min((a.translate(T),b.translate(T)) for a,b in (ps.norm(s) for s in st)),st)
print("Q/K/A-blind classes",len(c),"tricks",sorted(collections.Counter(len(s) for s in c.values()).items())[:12])
print("closest hand",sorted(collections.Counter(max(min(len(q[0]),len(q[1])) for q in s) for s in c.values()).items()),"(even is 20)")

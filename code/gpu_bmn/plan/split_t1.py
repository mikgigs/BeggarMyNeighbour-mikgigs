"""Sort placed positions by Q/K/A-blind pattern, classify each pattern by one loop, write the near-even ones and a sample."""
import collections, random, sys
sys.path.insert(0,"gpu_bmn")
import process_skeleton as ps
T=str.maketrans("QKA","XXX")
groups=collections.defaultdict(list)
for line in open("gpu_bmn/plan/t1_placed.txt"):
    d=line.strip()
    groups[d.translate(T)].append(d)
print("X patterns",len(groups),"placed",sum(map(len,groups.values())))
rng=random.Random(20261103)
near,far=[],[]
stat=collections.Counter()
for pat,ds in groups.items():
    x,y=ds[0].split('/');st=ps.loop_of((x,y,0))
    if not st: stat["first placement no loop"]+=len(ds); far+=ds; continue
    close=max(min(len(s[0]),len(s[1])) for s in st)
    stat[(close,"placed")]+=len(ds); stat[(close,"patterns")]+=1
    (near if close>=20 else far).extend(ds)
print(sorted(stat.items(),key=str))
open("gpu_bmn/plan/t1_near.txt","w").write("\n".join(near)+"\n")
s=rng.sample(far,min(120000,len(far)))
open("gpu_bmn/plan/t1_far_sample.txt","w").write("\n".join(s)+"\n")
print("near",len(near),"far",len(far),"sample",len(s))

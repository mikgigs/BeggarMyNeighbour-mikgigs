import sys, collections
sys.path.insert(0, "gpu_bmn")
import process_skeleton as ps
known = collections.defaultdict(set)
for line in open(ps.MASTER, encoding="utf-8"):
    if not line.startswith("#"):
        f = line.split()
        if f[0] == "4": known[int(f[1])].add(f[3].replace("/", ""))
by = collections.defaultdict(dict)
for l in open(sys.argv[1]):
    x, y = l.strip().split("/")
    st = ps.loop_of((x, y, 0))
    by[len(x) + len(y)].setdefault(min(ps.norm(s) for s in st), st)
with open(sys.argv[2], "w", newline="\n") as o:
    for size in sorted(by, reverse=True):
        half = size // 2; reach = 0; cut = 0; all_ = set(); tr = collections.Counter()
        for st in by[size].values():
            deals, complete = ps.rewind(st, half, 60)
            cut += not complete
            if deals:
                reach += 1; tr[len(st)] += 1; all_ |= deals
        new = all_ - known[size]
        for d in sorted(new):
            o.write(f"{d[:half]}/{d[half:]}\n")
        print("size", size, "cycles", len(by[size]), "cut", cut, "reachable", reach, sorted(tr.items()), "even deals", len(all_), "not in master", len(new), flush=True)

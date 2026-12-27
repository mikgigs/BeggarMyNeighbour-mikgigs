import sys, re, collections
sys.path.insert(0, "gpu_bmn")
import process_skeleton as ps
src = sys.argv[1]
pos = [l.split()[0] for l in open(src) if "/" in l]
pos = sorted(set(pos))
T = str.maketrans("QKA", "XXX")
out = collections.defaultdict(dict)
runs = collections.Counter()
for w in pos:
    x, y = ps.real_deck(w).split("/")
    big = x if len(x) > len(y) else y
    m = max(re.finditer("-+", big), key=lambda r: len(r.group()))
    runs[len(m.group())] += 1
    for k in range(2, len(m.group()), 2):
        nb = big[:m.start()] + big[m.start() + k:]
        a, b = (nb, y) if big is x else (x, nb)
        st = ps.loop_of((a, b, 0))
        if st:
            size = len(a) + len(b)
            c = max(min(len(s[0]), len(s[1])) for s in st)
            key = min((p.translate(T), q.translate(T)) for p, q in (ps.norm(s) for s in st))
            out[size].setdefault(key, (len(st), c, a + "/" + b))
print("positions", len(pos), "longest run", sorted(runs.items()))
with open(sys.argv[2], "w", newline="\n") as o:
    for size in sorted(out, reverse=True):
        v = out[size]
        need = size // 2 - 8
        good = [x for x in v.values() if x[1] >= need]
        print("size", size, "classes", len(v), "hand limit", need, "classes at or above", len(good), "tricks", sorted(collections.Counter(x[0] for x in v.values()).items())[:8], "closest", sorted(collections.Counter(x[1] for x in v.values()).items())[-4:])
        for x in v.values():
            o.write(x[2] + "\n")

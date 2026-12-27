"""3-court cycles moved up to a larger size by adding two blanks at a time to the big hand: grow3.py SIZE OUT HITS..."""
import collections, itertools, re, sys
sys.path.insert(0, "gpu_bmn")
import process_skeleton as ps
size, out_path = int(sys.argv[1]), sys.argv[2]
T = str.maketrans("QKA", "XXX")
hands = set()
for path in sys.argv[3:]:
    for l in open(path):
        for w in l.split():
            if "/" in w and "-" in w:
                x, y = w.split("/")
                if len(x) > len(y) and len(x) + len(y) < size:
                    hands.add((x, y))
out = {}
tried = 0
for x, y in sorted(hands):
    steps = (size - len(x) - len(y)) // 2
    if steps > 4:
        continue
    runs = [m.start() for m in re.finditer("-+", x)]
    for combo in itertools.combinations_with_replacement(runs, steps):
        h = x
        for s in sorted(combo, reverse=True):
            h = h[:s] + "--" + h[s:]
        tried += 1
        st = ps.loop_of((h, y, 0))
        if st:
            key = min((p.translate(T), q.translate(T)) for p, q in (ps.norm(s) for s in st))
            out.setdefault(key, (len(st), max(min(len(s[0]), len(s[1])) for s in st), h + "/" + y))
print("size", size, "from", len(hands), "tried", tried, "cycles", len(out), sorted(collections.Counter(v[:2] for v in out.values()).items()))
with open(out_path, "w", newline="\n") as o:
    for v in out.values():
        o.write(v[2] + "\n")

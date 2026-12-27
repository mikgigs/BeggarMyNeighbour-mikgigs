"""Cycles at sizes 42 to 52 moved to size 46 by adding or removing blanks in the big hand, two at a time: resize46.py OUT."""
import collections, itertools, re, sys
sys.path.insert(0, "gpu_bmn")
import process_skeleton as ps
T = str.maketrans("QKA", "XXX")
out = {}
tried = 0
for name in ["gaps42", "gaps44", "gaps48", "gaps50", "focus8"]:
    hands = {l.split()[0] for l in open(f"gpu_bmn/plan/{name}.infinite.txt") if "/" in l}
    for w in sorted(hands):
        x, y = w.split("/")
        steps = abs(46 - len(x) - len(y)) // 2
        runs = [m.span() for m in re.finditer("-+", x)]
        for combo in itertools.combinations_with_replacement(range(len(runs)), steps):
            h = x
            for r in sorted(combo, reverse=True):
                s, e = runs[r]
                if len(x) + len(y) < 46:
                    h = h[:s] + "--" + h[s:]
                elif combo.count(r) * 2 <= e - s:
                    h = h[:s] + h[s + 2:]
            if len(h) + len(y) != 46:
                continue
            tried += 1
            st = ps.loop_of((h, y, 0))
            if st:
                key = min((p.translate(T), q.translate(T)) for p, q in (ps.norm(s) for s in st))
                out.setdefault(key, (name, len(st), max(min(len(s[0]), len(s[1])) for s in st), h + "/" + y))
print("tried", tried, "cycles at 46", len(out), sorted(collections.Counter(v[:3] for v in out.values()).items()))
with open(sys.argv[1], "w", newline="\n") as o:
    for v in out.values():
        o.write(v[3] + "\n")

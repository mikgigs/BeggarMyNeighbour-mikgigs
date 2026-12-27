"""Growth test on the atlas: which cycles at size n become cycles at n+1 by inserting one blank?

For every atlas cycle (1 court from atlas_c1_cycles.txt, 2 courts from atlas_c2/), at every place of its smallest
position (leader hand, other hand) one blank is inserted; the new position is played: if it returns to itself it is
on a cycle at n+1 (a direct stretch). The cycle at n+1 is identified by its smallest position and looked up in the
atlas. Also: the KJ block of the 23-card 2-court cycle is stretched K-J, K--J, ... until it fails.
Usage (project root): python -u gpu_bmn/plan/atlas_growth.py  -> gpu_bmn/plan/atlas_growth.txt
"""
import collections, glob, json, os, re, sys
sys.path.insert(0, os.path.abspath("gpu_bmn/plan"))
from atlas import step


def cycle_from(pos, cap=200000):
    """States of the cycle if pos lies on one, else None."""
    seen = {pos: 0}; st = [pos]; x = pos
    for i in range(1, cap):
        x = step(*x)
        if x is None:
            return None
        if x == pos:
            return st
        if x in seen:
            return None                      # entered a cycle that does not contain pos
        seen[x] = i; st.append(x)
    return None


def load():
    cyc = {}
    for l in open("gpu_bmn/plan/atlas_c1_cycles.txt"):
        r = json.loads(l); cyc[(1, r["n"], r["key"])] = r["tricks"]
    for f in glob.glob("gpu_bmn/plan/atlas_c2/n*_c*.txt"):
        n = int(re.match(r"n(\d+)_c", os.path.basename(f)).group(1))
        for l in open(f):
            if l.startswith("#") or not l.strip():
                continue
            k, T, mn, mx = l.split(); cyc[(2, n, k)] = int(T)
    return cyc


def main():
    out = open("gpu_bmn/plan/atlas_growth.txt", "w")
    say = lambda s: (print(s, flush=True), out.write(s + "\n"))
    cyc = load()
    byn = collections.defaultdict(set)
    for (c, n, k) in cyc:
        byn[(c, n)].add(k)
    # 1. stretch the KJ block of the 23-card cycle
    a, b = "-----------Q-AJ-", "KAQ-KJ-"
    say("KJ block of the 2-court 23-card cycle:")
    for extra in range(0, 12):
        bb = b.replace("KJ", "K" + "-" * extra + "J")
        st = cycle_from((a, bb))
        say(f"  K{'-' * extra}J: n={len(a) + len(bb)}  " + (f"cycle of {len(st)} tricks" if st else "no cycle"))
        if not st and extra > 1:
            break
    # 2. growth map: one blank inserted anywhere in the smallest position
    say("\nGrowth map (one blank inserted into the smallest position of each cycle):")
    grow = collections.defaultdict(set); src = collections.Counter()
    for (c, n, k), T in sorted(cyc.items()):
        la, lb = k.split("/")
        tgt = set()
        for side in (0, 1):
            h = la if side == 0 else lb
            for i in range(len(h) + 1):
                hh = h[:i] + "-" + h[i:]
                pos = (hh, lb) if side == 0 else (la, hh)
                st = cycle_from(pos)
                if st:
                    tgt.add("/".join(min(st)))
        if tgt:
            src[(c, n)] += 1
            grow[(c, n, k)] = tgt
    for (c, n) in sorted(byn):
        m = len(byn[(c, n)])
        targets = set().union(*[grow[(cc, nn, k)] for (cc, nn, k) in grow if (cc, nn) == (c, n)]) if src[(c, n)] else set()
        inatlas = targets & byn.get((c, n + 1), set())
        say(f"  {c} court(s) n={n:>2}: {m:>4} cycles, {src[(c, n)]:>4} grow by one blank into a cycle at {n + 1}; "
            f"{len(targets)} distinct targets, {len(inatlas)} of the {len(byn.get((c, n + 1), set()))} atlas cycles at {n + 1}")


if __name__ == "__main__":
    main()

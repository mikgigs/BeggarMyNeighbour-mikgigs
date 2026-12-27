"""Statistics of balanced cycles (smallest hand >= 4) in the complete searches, CPU only, to aim the minimal-hand ladder.

Sources: ALL_INFINITE_DECKS_MASTER.txt at 1 and 2 courts (complete searches), and the 3-court cycles of the brute-force
weeks (brute/analysis_cycles.txt). Per cycle: size n, tricks, smallest hand m, closest hand, largest pile won in one
trick (swing), and whether it is a mirror cycle (after half the period the position is the start with players exchanged).
Output: gpu_bmn/plan/balanced_stats.txt
Usage (project root): python -u gpu_bmn/plan/balanced_stats.py
"""
import collections, os, sys, time
sys.path.insert(0, os.path.abspath("gpu_bmn"))
import process_skeleton as ps

OUT = os.path.abspath("gpu_bmn/plan/balanced_stats.txt")


def stats(st):
    """States are (hand of player 0, hand of player 1, player to move)."""
    T = len(st)
    small = [min(len(s[0]), len(s[1])) for s in st]
    a = [len(s[0]) for s in st]
    swing = max(abs(a[(i + 1) % T] - a[i]) for i in range(T))
    x, y, p = st[0]
    mirror = T % 2 == 0 and st[T // 2] == (y, x, p ^ 1)
    return T, min(small), max(small), swing, mirror


def main():
    t0 = time.time()
    out = open(OUT, "w")
    say = lambda s: (print(s, flush=True), out.write(s + "\n"), out.flush())
    say(f"Balanced cycles in the complete searches, {time.strftime('%Y-%m-%d %H:%M')} (balanced_stats.py)\n")
    cyc = collections.defaultdict(dict)              # (courts, n) -> key -> stats
    for l in open("ALL_INFINITE_DECKS_MASTER.txt"):
        w = l.split()
        if len(w) > 3 and w[0] in ("1", "2"):
            x, y = w[3].split("/")
            st = ps.loop_of((x, y, 0))
            if st:
                k = min(ps.norm(s) for s in st)
                if k not in cyc[(int(w[0]), int(w[1]))]:
                    cyc[(int(w[0]), int(w[1]))][k] = stats(st)
    for l in open("gpu_bmn/plan/brute/analysis_cycles.txt"):
        w = l.split()
        x, y = w[w.index("cycle") + 1].split("/")
        st = ps.loop_of((x, y, 0))
        cyc[(w[0], int(w[0].rsplit("_", 1)[1]))][min(ps.norm(s) for s in st)] = stats(st)
    allb = []
    for (c, n) in sorted(cyc, key=lambda t: (str(t[0]), t[1])):
        v = list(cyc[(c, n)].values())
        bal = [s for s in v if s[1] >= 4]
        allb += [(c, n) + s for s in bal]
        if v:
            say(f"courts {c} n={n}: {len(v)} cycles, {len(bal)} balanced"
                + (f"; m {sorted(collections.Counter(s[1] for s in bal).items())}, closest {sorted(set(s[2] for s in bal))}, "
                   f"mirror {sum(s[4] for s in bal)}, swing {min(s[3] for s in bal)}-{max(s[3] for s in bal)}" if bal else ""))
    say("\nAll balanced cycles:")
    for name, rows in (("1 and 2 courts", [r for r in allb if r[0] in (1, 2)]), ("3 courts / 3 ranks (brute force)", [r for r in allb if r[0] not in (1, 2)])):
        if not rows:
            continue
        mn = sorted(r[3] / r[1] for r in rows)
        cl = [r[1] // 2 - r[4] for r in rows]
        say(f"  {name}: {len(rows)} cycles")
        say(f"    m/n: min {mn[0]:.3f}, median {mn[len(mn) // 2]:.3f}, max {mn[-1]:.3f}; "
            f"share with m/n <= 0.2: {100 * sum(x <= 0.2 for x in mn) / len(mn):.0f}%, <= 0.25: {100 * sum(x <= 0.25 for x in mn) / len(mn):.0f}%")
        say(f"    n/2 - closest hand: {sorted(collections.Counter(cl).items())}")
        say(f"    mirror cycles: {sum(r[6] for r in rows)} of {len(rows)}; even period {sum(r[2] % 2 == 0 for r in rows)}")
        say(f"    largest pile in one trick / n: median {sorted(r[5] / r[1] for r in rows)[len(rows) // 2]:.2f}")
    say(f"\ndone in {time.time() - t0:.0f} s")


if __name__ == "__main__":
    main()

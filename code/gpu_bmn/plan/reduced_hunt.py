"""Hit-finder for the open reduced-pack gaps (2026-11-07): for each pack and size, the minimal-hand
search (gpu_bmn/minhand_enum2.exe) over every smallest hand of 2 to 4 cards and every tail (reduced_plan.py), then the
distinct cycles are rewound to equal deals (one CPU thread, 60 s per cycle, closest hand first) while the GPU goes on
with the next gap. Cheapest gaps first. Output in gpu_bmn/plan/reduced/: hunt_report.txt, DEALS_<pack>_<n>.txt.
Usage: reduced_hunt.py            run all;  reduced_hunt.py rewind PACK N   (internal: the rewind of one gap)
       reduced_hunt.py c4three    the 4-court three-rank gaps up to 36 cards (gap map of 2026-11-08)"""
import collections, os, subprocess, sys, time
sys.path.insert(0, "gpu_bmn"); sys.path.insert(0, "gpu_bmn/plan")
import process_skeleton as ps
from cycle_surgery import key
from reduced_plan import parts

D = "gpu_bmn/plan/reduced"
REPORT = f"{D}/hunt_report.txt"
EXE = os.path.abspath("gpu_bmn/minhand_enum2.exe")
GAPS = {"JJJJQQQQ": [48], "JJJJKKKK": [40, 42, 52], "JJJJAAAA": [44], "QQQQAAAA": [42, 48, 50, 52],
        "KKKKAAAA": [46, 48, 50, 52], "JJJQQQKKK": [28, 32, 34, 40, 42, 44, 46, 48, 50, 52],
        "JJJQQQAAA": [28, 30, 32, 34, 40, 42, 44, 46, 48, 50, 52], "JJJKKKAAA": [44, 46, 48, 50, 52],
        "QQQKKKAAA": [42, 44, 46, 48, 50, 52]}
# c=4, three ranks: open sizes up to 36 in the gap list of 2026-11-08 (sampled 1e9 or untried)
GAPS_C4THREE = {"JJJJQQQQKKKK": [12, 14, 16, 18, 20, 22, 26, 30, 32, 34, 36],
                "JJJJQQQQAAAA": [12, 14, 16, 18, 20, 22, 26, 30, 32, 34, 36],
                "JJJJKKKKAAAA": [12, 14, 16, 18, 20, 22, 30, 32, 34, 36],
                "QQQQKKKKAAAA": [12, 14, 16, 18, 20, 22, 24, 26, 28, 30, 32, 36]}


def say(m):
    with open(REPORT, "a") as f:
        f.write(time.strftime("%m-%d %H:%M ") + m + "\n")


def name(s):
    return s.replace("-", "b")


def rewind(pack, n):
    cyc = {}
    for f in sorted(os.listdir(D)):
        if f.startswith(f"mh_{pack}_{n}_") and f.endswith(".txt"):
            for l in open(f"{D}/{f}"):
                w = l.split()
                if w and "/" in w[0]:
                    b, s = w[0].split("/"); st = ps.loop_of((b, s, 0))
                    if st:
                        cyc.setdefault(key(st), st)
    order = sorted(cyc.values(), key=lambda st: -max(min(len(x), len(y)) for x, y, _ in st))
    deals, done, t0 = set(), 0, time.time()
    for st in order:
        got, _ = ps.rewind(st, n // 2, 60)
        for d in got:
            if ps.loop_of((d[:n // 2], d[n // 2:], 0)):
                deals.add(d[:n // 2] + "/" + d[n // 2:])
        done += 1
    with open(f"{D}/DEALS_{pack}_{n}.txt", "w") as f:
        for d in sorted(deals):
            f.write(d + "\n")
    ch = collections.Counter(max(min(len(x), len(y)) for x, y, _ in st) for st in order)
    say(f"  rewind {pack} {n}: {len(cyc)} cycles (closest hand: count {sorted(ch.items())}), rewound {done}, "
        f"{len(deals)} equal infinite deals{' - GAP CLOSED' if deals else ''}, {time.time() - t0:.0f} s")


def main(gaps=GAPS):
    os.makedirs(D, exist_ok=True)
    jobs = sorted(((sum(p for _, _, p in parts(pk, n, 4)), pk, n) for pk, ns in gaps.items() for n in ns))
    say(f"reduced-pack hunt: {len(jobs)} gaps, {sum(j[0] for j in jobs):.3g} positions, smallest hand 2-4 cards")
    rw = None
    for tot, pk, n in jobs:
        t0 = time.time(); hits = 0
        for S, T, p in parts(pk, n, 4):
            out = f"{D}/mh_{pk}_{n}_{name(S)}_{name(T)}.txt"
            subprocess.run([EXE, str(n), pk, S, T, "20000", out],
                           stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            hits += sum(1 for _ in open(out)) if os.path.exists(out) else 0
        el = time.time() - t0
        say(f"{pk} {n}: {tot:.3g} positions in {el:.0f} s ({tot / max(el, 1):.3g}/s), {hits} hits")
        if rw:
            rw.wait()
        rw = subprocess.Popen([sys.executable, "gpu_bmn/plan/reduced_hunt.py", "rewind", pk, str(n)])
    if rw:
        rw.wait()
    say("reduced-pack hunt finished")


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "rewind":
        rewind(sys.argv[2], int(sys.argv[3]))
    elif len(sys.argv) > 1 and sys.argv[1] == "c4three":
        main(GAPS_C4THREE)
    else:
        main()

"""Block words of all known reduced-pack cycles (2026-11-10: iterated with the new 3-rank finds on the remaining gaps).
Sources: every reduced/DEALS_<pack>_<n>.txt with a Jack in the pack, and the cycles of the rsolve hits (reachable or not).
Writes gpu_bmn/plan/rwords.txt (the words) and gpu_bmn/plan/rmol10.txt (mol10 plus the words), and prints how many are new.
Usage, from the project root: rwords.py"""
import glob, os, re, sys
sys.path.insert(0, "gpu_bmn"); sys.path.insert(0, "gpu_bmn/plan")
import process_skeleton as ps
from newfinds import words, known_words

P = "gpu_bmn/plan"


def cycles():
    seen = {}
    files = [f for f in glob.glob(f"{P}/reduced/DEALS_*.txt") if "LONG" not in f and "J" in os.path.basename(f)]
    files += glob.glob(f"{P}/rsolve/*.infinite.txt")
    for f in files:
        for l in open(f):
            w = l.split()
            if w and "/" in w[0]:
                a, b = w[0].split("/")
                st = ps.loop_of((a, b, 0))
                if st:
                    seen.setdefault(min(ps.norm(s) for s in st), st)
    return seen, len(files)


def main():
    cyc, nf = cycles()
    allw, no2 = set(), 0
    for st in cyc.values():
        ws = words(st)
        if ws is None:
            no2 += 1
            continue
        allw.update(ws)
    kw = known_words()
    mol10 = set()
    for l in open(f"{P}/mol10.txt"):
        w = l.split()
        if len(w) >= 2:
            mol10.add((w[0], w[1]))
    new = allw - kw
    with open(f"{P}/rwords.txt", "w") as f:
        f.write("".join(f"{a} {b}\n" for a, b in sorted(allw)))
    with open(f"{P}/rmol10.txt", "w") as f:
        f.write("".join(f"{a} {b}\n" for a, b in sorted(allw | mol10)))
    print(f"{nf} files, {len(cyc)} cycles ({no2} without a 2-card hand), {len(allw)} words, {len(allw - mol10)} not in mol10, "
          f"{len(new)} in no word list; rmol10.txt has {len(allw | mol10)} words", flush=True)
    print("longest new words:", ", ".join(f"{a} {b}" for a, b in sorted(new, key=lambda w: -len(w[0]))[:8]))


if __name__ == "__main__":
    main()

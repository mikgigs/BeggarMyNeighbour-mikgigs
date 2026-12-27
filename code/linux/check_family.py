"""Test the A/K family property: for each known infinite deal, play every member of its A/K family (same blanks, J, Q;
the K/A slots refilled with every choice of King positions) and count infinite members. A family is PARTIAL if some
members end and some do not. Also reports whether the representative (Kings first in deal-string order, hand 1 then
hand 2) is infinite. Usage: NPROC=8 python3 check_family.py  -> ak/family_summary.txt, ak/partial_families.txt"""
import os, itertools, collections
from multiprocessing import Pool
from cycles import cycle_of
from check_ak import deal_info
os.chdir(os.path.dirname(os.path.abspath(__file__)))

def members(d):
    s = d.replace("/", ""); h = d.index("/"); slots = [i for i, x in enumerate(s) if x in "KA"]; nk = s.count("K")
    for ks in itertools.combinations(slots, nk):
        t = list(s)
        for i in slots: t[i] = "K" if i in ks else "A"
        t = "".join(t); yield t[:h] + "/" + t[h:]

def fam(d):
    ms = list(members(d)); inf = [m for m in ms if cycle_of(m, 100000)]
    rep = ms[0]   # combinations() in index order: first member = Kings on the first slots
    return d, len(ms), len(inf), rep in inf, inf

if __name__ == "__main__":
    want = {(3, n) for n in range(28, 53, 2)} | {(4, n) for n in range(24, 53, 2)}
    deals = collections.defaultdict(set)
    for l in open("../ALL_INFINITE_DECKS_MASTER.txt"):
        f = l.split()
        if f and f[0] in "34" and (int(f[0]), int(f[1])) in want: deals[(int(f[0]), int(f[1]))].add(f[3])
    out = open("ak/family_summary.txt", "w"); part = open("ak/partial_families.txt", "w")
    say = lambda s: (print(s, flush=True), out.write(s + "\n"), out.flush())
    say("c n: families tested | complete (all infinite) | partial | partial with representative FINITE")
    with Pool(int(os.environ.get("NPROC", "8"))) as pool:
        for key in sorted(deals):
            # one deal per family: canonical key = deal with K/A replaced by H
            reps = {}
            for d in deals[key]: reps.setdefault(d.replace("K", "H").replace("A", "H"), d)
            todo = list(reps.values())
            if len(todo) > 3000: todo = todo[:3000]   # cap per size; stated in the output
            tot = full = partial = repfin = 0
            for d, nm, ni, repinf, inf in pool.imap_unordered(fam, todo, chunksize=4):
                tot += 1; full += ni == nm
                if ni < nm:
                    partial += 1; repfin += not repinf
                    part.write(f"c={key[0]} n={key[1]} infinite {ni}/{nm} representative_infinite={repinf} example_infinite={inf[0]}\n")
            say(f"c={key[0]} n={key[1]}: {tot} families{' (capped at 3000)' if len(reps) > 3000 else ''} | {full} | {partial} | {repfin}")

"""What the master file gained since a snapshot: new cycles per pack and their block words.

Usage: newfinds.py snap SNAPSHOT          write the (courts, size, deal) rows of the master file, sorted
       newfinds.py diff SNAPSHOT OUTDIR   compare the master file with SNAPSHOT; write to OUTDIR
           pos_c{C}_{Z}.txt   one position of each new cycle (a junction position when there is one)
           cycle_words.txt    all block words of the new cycles
           new_words.txt      the block words of the new cycles that are in none of the word lists
       and print a line per pack with the new deals, the new cycles by length and the new words.
"""
import collections, glob, os, sys
sys.path.insert(0, "gpu_bmn"); sys.path.insert(0, "gpu_bmn/plan")
import process_skeleton as ps
from reach_analysis import info

MASTER = "ALL_INFINITE_DECKS_MASTER.txt"


def rows():
    for l in open(MASTER):
        w = l.split()
        if len(w) > 3 and "/" in w[3]:
            yield f"{w[0]} {w[1]} {w[3]}"


def words(st):
    I = info(st); n = len(st)
    ch = [int(I[i][0] != I[i - 1][0]) for i in range(n)]
    j = [i for i in range(n) if min(len(st[i][0]), len(st[i][1])) == 2]
    if not j:
        return None
    out = []
    for k, s in enumerate(j):
        e = j[(k + 1) % len(j)]
        idx = [(s + m) % n for m in range(((e - s - 1) % n) + 1)]
        out.append(("".join(str(ch[i]) for i in idx), "".join(I[i][1] for i in idx)))
    return out


def known_words():
    files = glob.glob("gpu_bmn/plan/alpha*.txt") + glob.glob("gpu_bmn/plan/mol*.txt") + glob.glob("gpu_bmn/plan/t6_*.txt") \
        + glob.glob("gpu_bmn/plan/*new_words*.txt") + ["gpu_bmn/alphabet_all.txt", "gpu_bmn/plan/day_alpha.txt"]
    k = set()
    for f in files:
        try:
            for l in open(f):
                w = l.split()
                if len(w) >= 2 and set(w[0]) <= set("01") and len(w[0]) == len(w[1]):
                    k.add((w[0], w[1]))
        except (OSError, UnicodeDecodeError):
            pass
    return k


def main():
    if sys.argv[1] == "snap":
        with open(sys.argv[2], "w") as f:
            f.write("".join(r + "\n" for r in sorted(set(rows()))))
        return
    old = set(l.rstrip("\n") for l in open(sys.argv[2]))
    out = sys.argv[3]; os.makedirs(out, exist_ok=True)
    for f in glob.glob(os.path.join(out, "pos_c*.txt")):
        os.remove(f)
    new = collections.defaultdict(list)
    for r in rows():
        if r not in old:
            c, z, d = r.split()
            new[(int(c), int(z))].append(d)
    kw = known_words(); nw = collections.Counter(); allw = set(); total = 0
    for (c, z), deals in sorted(new.items()):
        cyc = {}
        for d in deals:
            x, y = d.split("/"); st = ps.loop_of((x, y, 0))
            if st:
                cyc.setdefault(min(ps.norm(s) for s in st), st)
        # a cycle is new when no deal of the snapshot for this pack enters it
        oldk = set()
        for r in old:
            if r.startswith(f"{c} {z} "):
                x, y = r.split()[2].split("/"); st = ps.loop_of((x, y, 0))
                if st:
                    oldk.add(min(ps.norm(s) for s in st))
        fresh = {k: st for k, st in cyc.items() if k not in oldk}
        here = collections.Counter()
        no2 = 0
        with open(os.path.join(out, f"pos_c{c}_{z}.txt"), "w") as f:
            for k, st in fresh.items():
                j = [s for s in st if min(len(s[0]), len(s[1])) == 2]
                a, b = ps.norm(j[0] if j else st[0])
                f.write(f"{a}/{b}\n")
                ws = words(st)
                if ws is None:
                    no2 += 1
                    continue
                for w in ws:
                    allw.add(w)
                    if w not in kw:
                        here[w] += 1; nw[w] += 1
        total += len(deals)
        print(f"courts {c}, size {z}: {len(deals):,} new deals, {len(fresh)} new cycles by length "
              f"{sorted(collections.Counter(len(s) for s in fresh.values()).items())}, without a 2-card hand {no2}, "
              f"new words {len(here)}", flush=True)
    with open(os.path.join(out, "cycle_words.txt"), "w") as f:
        f.write("".join(f"{a} {b}\n" for a, b in sorted(allw)))
    with open(os.path.join(out, "new_words.txt"), "w") as f:
        f.write("".join(f"{a} {b}\n" for a, b in sorted(nw)))
    print(f"total {total:,} new deals, {len(allw)} words in the new cycles, {len(nw)} of them in no word list: " + ", ".join(f"{a} {b}" for a, b in sorted(nw)[:20]))


if __name__ == "__main__":
    main()

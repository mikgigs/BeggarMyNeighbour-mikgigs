"""Cycle analysis of everything the brute-force weeks found (brute_weeks.py), CPU only.

For each search with infinite deals:
  full 3-court packs: decks in brute/<tag>/s*.decks; reference = ALL_INFINITE_DECKS_MASTER.txt (courts 3, same size),
      i.e. what the earlier methods (junctions, block solver, surgery) had found;
  three court ranks: reduced/DEALS_<pack>_<n>.txt; reference = the minimal-hand hunt hits reduced/mh_<pack>_<n>_*.txt
      (positions big/small, the big hand leads).
Every deal is replayed to a repeat. A cycle is identified by the least of its positions written mover first.
Per cycle: tricks, equal deals reaching it, smallest hand (min over the cycle of the smaller hand), closest hand
(max of the same), and whether the reference already had it.
Output: brute/analysis.txt (summary) and brute/analysis_cycles.txt (one line per cycle).
Usage (project root): python -u gpu_bmn/plan/brute_analysis.py [THREADS]
"""
import collections, glob, multiprocessing, os, re, sys, time
sys.path.insert(0, "gpu_bmn")
import process_skeleton as ps

D = "gpu_bmn/plan/brute"
R = "gpu_bmn/plan/reduced"


def cyc(state):
    st = ps.loop_of(state)
    if not st:
        return None
    k = min(ps.norm(s) for s in st)
    hands = [min(len(s[0]), len(s[1])) for s in st]
    return k, len(st), min(hands), max(hands)


def deal_job(d):
    x, y = d.split("/")
    return d, cyc((x, y, 0))


def pos_job(p):
    x, y = p.split("/")
    return p, cyc((x, y, 0))


def searches():
    """(tag, pack, n, complete) for every search in the report that has infinite deals, running ones included."""
    done, seen = set(), []
    for l in open(f"{D}/report.txt"):
        m = re.search(r" (\w+)_(\d+): (started|COMPLETE)", l)
        if m:
            tag = f"{m.group(1)}_{m.group(2)}"
            if tag not in [s[0] for s in seen]:
                seen.append((tag, m.group(1), int(m.group(2))))
            if m.group(3) == "COMPLETE":
                done.add(tag)
    return [(t, p, n, t in done) for t, p, n in seen]


def main():
    threads = int(sys.argv[1]) if len(sys.argv) > 1 else 12
    t0 = time.time()
    summary, lines = [], []
    master = collections.defaultdict(list)
    for l in open("ALL_INFINITE_DECKS_MASTER.txt"):
        w = l.split()
        if len(w) > 3 and w[0] == "3":
            master[int(w[1])].append(w[3])
    with multiprocessing.Pool(threads) as pool:
        for tag, pack, n, complete in searches():
            if pack == "JQKA3":
                deals = [l.strip() for f in sorted(glob.glob(f"{D}/{tag}/s*.decks")) for l in open(f) if l.strip()]
                ref, refname = master[n], f"master (3 courts, {n})"
                refjob = deal_job
            else:
                f = f"{R}/DEALS_{pack}_{n}.txt"
                deals = [l.strip() for l in open(f) if l.strip()] if os.path.exists(f) else []
                ref = [l.split()[0] for g in glob.glob(f"{R}/mh_{pack}_{n}_*.txt") if not g.endswith(".progress")
                       for l in open(g) if "/" in l]
                refname, refjob = f"minimal-hand hunt ({len(ref)} hits)", pos_job
            if not deals:
                continue
            res = pool.map(deal_job, deals, chunksize=16)
            bad = [d for d, c in res if c is None]
            cycles = {}
            for d, c in res:
                if c:
                    e = cycles.setdefault(c[0], [c[1], c[2], c[3], 0])
                    e[3] += 1
            refkeys = {c[0] for _, c in pool.map(refjob, ref, chunksize=16) if c}
            new = [k for k in cycles if k not in refkeys]
            newdeals = sum(cycles[k][3] for k in new)
            byt = collections.Counter(v[0] for v in cycles.values())
            byh = collections.Counter(v[1] for v in cycles.values())
            summary.append(
                f"{tag} ({'complete' if complete else 'RUNNING, partial'}): {len(deals):,} equal deals, {len(bad)} not infinite, "
                f"{len(cycles)} cycles\n"
                f"    tricks -> cycles {sorted(byt.items())}\n"
                f"    smallest hand -> cycles {sorted(byh.items())}\n"
                f"    closest hand {min(v[2] for v in cycles.values())}-{max(v[2] for v in cycles.values())}\n"
                f"    reference {refname}: {len(refkeys)} cycles; NOT in it: {len(new)} cycles, {newdeals:,} deals\n")
            for k, v in sorted(cycles.items(), key=lambda kv: (-kv[1][3], kv[1][0])):
                ex = next(d for d, c in res if c and c[0] == k)
                lines.append(f"{tag} tricks {v[0]} deals {v[3]} smallest {v[1]} closest {v[2]} "
                             f"{'known' if k in refkeys else 'NEW'} cycle {k[0]}/{k[1]} e.g. {ex}")
            print(summary[-1], f"({time.time() - t0:.0f} s)", flush=True)
    head = f"Brute-force weeks: cycle analysis, {time.strftime('%Y-%m-%d %H:%M')} (brute_analysis.py)\n\n"
    open(f"{D}/analysis.txt", "w").write(head + "\n".join(summary))
    open(f"{D}/analysis_cycles.txt", "w").write("\n".join(lines) + "\n")
    print(f"done in {time.time() - t0:.0f} s", flush=True)


if __name__ == "__main__":
    main()

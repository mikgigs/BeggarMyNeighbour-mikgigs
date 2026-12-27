"""Complete backward rewinding of every full-pack 52-card bank cycle with unknown reach (2026-11-17: main goal is the
number of infinite deals at 52, full pack). CPU, resumable by chunk.

Cycles: bank + inbox, pack AAAAJJJJKKKKQQQQ, size 52, reach not 'yes'/'no' (592,902 on 2026-11-17). Sorted, cut into
chunks of 20,000. Per cycle: process_skeleton.rewind with no time limit (state cap 300,000 as in rewind_full); every
equal-hand state is a deal, each replayed to its loop. Per chunk: gpu_bmn/plan/rewind52/c<k>.txt (key, states-complete
flag, number of deals) and c<k>.deals.txt; c<k>.done when finished. A report line per chunk in rewind52/report.txt.
Merge afterwards: python gpu_bmn/plan/merge_files.py 4 52 bank_rewind52_20261117 gpu_bmn/plan/rewind52/c*.deals.txt
Usage (project root): python -u gpu_bmn/plan/rewind52.py THREADS
"""
import json, multiprocessing, os, sys, time
sys.path.insert(0, os.path.abspath("gpu_bmn"))
import process_skeleton as ps

D = "gpu_bmn/plan/rewind52"; CH = 20000


def one(k):
    a, b = k.split("/"); st = ps.loop_of((a, b, 0))
    if not st:
        return k, 0, []
    d, complete = ps.rewind(st, 26, 1e9)
    return k, int(complete), sorted(x for x in d if ps.loop_of((x[:26], x[26:], 0)))


def main():
    threads = int(sys.argv[1]) if len(sys.argv) > 1 else 14
    os.makedirs(D, exist_ok=True)
    say = lambda m: (print(f"{time.strftime('%m-%d %H:%M')} {m}", flush=True),
                     open(f"{D}/report.txt", "a").write(f"{time.strftime('%m-%d %H:%M')} {m}\n"))
    if not os.path.exists(f"{D}/keys.txt"):
        keys = {}
        for f in ("gpu_bmn/plan/cycle_bank.jsonl", "gpu_bmn/plan/cycle_bank_inbox.jsonl"):
            for l in open(f):
                if '"AAAAJJJJKKKKQQQQ"' not in l:
                    continue
                j = l.find('"key": "')
                if j < 0 or l.find('"', j + 8) - (j + 8) != 53:
                    continue
                e = json.loads(l); k = e["key"]
                r = e.get("reach")
                if r in ("yes", "no"):
                    keys[k] = r
                else:
                    keys.setdefault(k, "?")
        todo = sorted(k for k, r in keys.items() if r == "?")
        open(f"{D}/keys.txt", "w").write("".join(k + "\n" for k in todo))
    todo = [l.strip() for l in open(f"{D}/keys.txt") if l.strip()]
    nch = (len(todo) + CH - 1) // CH
    say(f"rewind52: {len(todo):,} cycles with unknown reach, {nch} chunks of {CH:,}, {threads} threads")
    tot_reach = tot_deals = 0
    with multiprocessing.Pool(threads) as pool:
        for c in range(nch):
            if os.path.exists(f"{D}/c{c}.done"):
                continue
            t0 = time.time(); part = todo[c * CH:(c + 1) * CH]; reach = deals = capped = 0
            with open(f"{D}/c{c}.txt", "w") as fo, open(f"{D}/c{c}.deals.txt", "w") as fd:
                for k, complete, d in pool.imap_unordered(one, part, chunksize=50):
                    fo.write(f"{k} {complete} {len(d)}\n"); capped += not complete
                    if d:
                        reach += 1; deals += len(d)
                        fd.write(f"# cycle {k}\n" + "".join(f"{x[:26]}/{x[26:]}\n" for x in d))
            open(f"{D}/c{c}.done", "w").close(); tot_reach += reach; tot_deals += deals
            say(f"chunk {c + 1} of {nch}: {len(part):,} cycles, {reach} reachable, {deals:,} deals (before merging), "
                f"{capped} capped, {time.time() - t0:.0f} s")
    say("rewind52 finished")


if __name__ == "__main__":
    main()

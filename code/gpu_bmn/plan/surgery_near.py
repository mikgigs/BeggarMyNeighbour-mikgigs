"""Targeted surgery on near-miss gap cycles (2026-11-17). CPU, resumable per cycle.

Seeds: cycles in gpu_bmn/plan/backward_profile/gaps.jsonl whose complete history ends at most MAXOFF cards from equal hands
(near misses). For every position on a seed's loop: every move of one blank to another place (either hand), and every swap
of two different cards (either hand); hand sizes and the pack stay the same. Each result is played to its loop. A new cycle
(not in the bank) is banked (source surgery_20261117); if its size is a gap size of its pack it is rewound completely and
any infinite deals are written to gpu_bmn/plan/surgery/deals_<PACK>_<n>.txt.
Usage (project root): python -u gpu_bmn/plan/surgery_near.py MAXOFF THREADS
"""
import json, multiprocessing, os, sys, time
sys.path.insert(0, os.path.abspath("gpu_bmn")); sys.path.insert(0, os.path.abspath("gpu_bmn/plan"))
import process_skeleton as ps
from cycle_bank import add
from gap_proofs import GAPS

D = "gpu_bmn/plan/surgery"


def key(st):
    return min("/".join(ps.norm(s)) for s in st)


def job(args):
    pack, k = args
    a, b = k.split("/"); st = ps.loop_of((a, b, 0)); out = set()
    for x, y, p in st:
        s = x + y; cut = len(x); L = len(s)
        cands = set()
        for i in range(L):
            if s[i] != "-":
                continue
            t = s[:i] + s[i + 1:]
            for j in range(L):
                u = t[:j] + "-" + t[j:]
                if u != s:
                    cands.add(u)
        for i in range(L):
            for j in range(i + 1, L):
                if s[i] != s[j]:
                    u = list(s); u[i], u[j] = u[j], u[i]; cands.add("".join(u))
        for u in cands:
            q = ps.loop_of((u[:cut], u[cut:], p))
            if q:
                out.add(key(q))
    return pack, k, out


def deals_of(args):
    pack, k = args
    a, b = k.split("/"); n = len(a) + len(b); st = ps.loop_of((a, b, 0))
    d, complete = ps.rewind(st, n // 2, 1e9)
    return pack, k, n, sorted(x for x in d if ps.loop_of((x[:n // 2], x[n // 2:], 0)))


def main():
    maxoff, threads = int(sys.argv[1]), int(sys.argv[2])
    os.makedirs(D, exist_ok=True)
    say = lambda m: (print(f"{time.strftime('%m-%d %H:%M')} {m}", flush=True),
                     open(f"{D}/report.txt", "a").write(f"{time.strftime('%m-%d %H:%M')} {m}\n"))
    seeds = [(r["pack"], r["key"]) for r in map(json.loads, open("gpu_bmn/plan/backward_profile/gaps.jsonl"))
             if r["complete"] and r["deals"] == 0 and r["best_balance"] <= maxoff
             and len(r["key"]) - 1 in GAPS.get(r["pack"], [])]
    seeds = sorted(set(seeds))
    bank = set()
    for f in ("gpu_bmn/plan/cycle_bank.jsonl", "gpu_bmn/plan/cycle_bank_inbox.jsonl"):
        for l in open(f):
            j = l.find('"key": "')
            if j >= 0:
                bank.add(l[j + 8:l.index('"', j + 8)])
    donef = f"{D}/done.txt"; done = set(l.strip() for l in open(donef)) if os.path.exists(donef) else set()
    todo = [s for s in seeds if f"{s[0]} {s[1]}" not in done]
    say(f"surgery: {len(seeds)} near-miss seeds (within {maxoff} cards), {len(todo)} to do, {threads} threads")
    t0 = time.time(); nnew = 0; reach = 0
    with multiprocessing.Pool(threads) as pool:
        for i, (pack, k, out) in enumerate(pool.imap_unordered(job, todo, chunksize=1), 1):
            new = sorted(x for x in out if x not in bank)
            bank |= set(new); nnew += len(new)
            for x in new:
                add(pack, x, "surgery_20261117")
            gap_new = [(pack, x) for x in new if len(x) - 1 in GAPS.get(pack, [])]
            for pk, kk, n, d in pool.imap_unordered(deals_of, gap_new, chunksize=1):
                if d:
                    reach += 1
                    with open(f"{D}/deals_{pk}_{n}.txt", "a") as f:
                        f.write(f"# cycle {kk}\n" + "".join(f"{x[:n // 2]}/{x[n // 2:]}\n" for x in d))
                    say(f"REACHABLE: {pk} {n} {kk}: {len(d)} infinite deals")
            with open(donef, "a") as f:
                f.write(f"{pack} {k}\n")
            say(f"[{i}/{len(todo)}] {pack} {len(k) - 1}: {len(out)} cycles from surgery, {len(new)} new, "
                f"{len(gap_new)} new at gap sizes ({time.time() - t0:.0f} s)")
    say(f"surgery finished: {nnew} new cycles, {reach} reachable at gap sizes")


if __name__ == "__main__":
    main()

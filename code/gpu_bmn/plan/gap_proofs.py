"""Complete backward rewinding of every bank cycle at the gap sizes (2026-11-17). CPU, one process, resumable.

A gap = pack and even size with no known infinite deal. For every bank cycle there, backward_profile.profile() rewinds
the whole history (CAP states; a capped cycle is reported, not proven). A complete history with no equal-hand state
proves that no deal reaches the cycle. Results per cycle in gpu_bmn/plan/backward_profile/gaps.jsonl (finished cycles
skipped on restart); a table per pack and size in gpu_bmn/plan/backward_profile/gaps_summary.txt.
Usage (project root): python -u gpu_bmn/plan/gap_proofs.py [CAP]
"""
import collections, json, os, sys, time
sys.path.insert(0, os.path.abspath("gpu_bmn/plan"))
from backward_profile import profile

R = range(12, 53, 2)
GAPS = {  # closed 2026-11-17/18 and removed: JKA4 44, JQK4 46, QKA4 44 46, JKA3 52. pack: gap sizes (even, 12..52), from AMM/table_all_sizes.tex, gpu_bmn/plan/reduced/DEALS_* and
# the linux/ reduced-pack gap list of 2026-11-17 (the DEALS_* files miss sizes known from the linux/ searches:
# 3 each JKA 18-42, JQK and JQA 18-26, JQK 30; 4 each JQK 28 - first run listed those as gaps by mistake)
    "AJKQ": [n for n in R if n not in (18, 30, 32, 34, 36, 38, 40, 42, 44, 46, 48, 50, 52)],
    "AAJJKKQQ": [n for n in R if n not in (14, 16, 18, 24, 28, 38, 44, 46, 48, 50)],
    "AAAJJJKKKQQQ": [n for n in R if n < 24] + [42, 50],
    "AAAAJJJJKKKKQQQQ": [n for n in R if n < 24],
    "AAAAJJJJKKKK": [n for n in R if n <= 22] + [32, 50, 52],
    "AAAAJJJJQQQQ": [n for n in R if n <= 22] + [32, 34, 44, 46],
    "JJJJKKKKQQQQ": [n for n in R if n <= 22 and n != 14] + [30, 32, 34, 44, 50, 52],
    "AAAAKKKKQQQQ": [n for n in R if n <= 30 and n != 24] + [42, 48, 50, 52],
    "AAAJJJKKK": [n for n in R if n <= 16] + [48, 50],
    "AAAJJJQQQ": [n for n in R if n <= 16] + [32, 34, 46, 52],
    "JJJKKKQQQ": [n for n in R if n <= 16] + [32, 42, 46, 48],
    "AAAKKKQQQ": [n for n in R if n <= 22] + [44, 46, 48, 50],
}
D = "gpu_bmn/plan/backward_profile"


def main():
    cap = int(sys.argv[1]) if len(sys.argv) > 1 else 2000000
    want = {(p, n) for p, ns in GAPS.items() for n in ns}
    cyc = {}
    for f in ("gpu_bmn/plan/cycle_bank.jsonl", "gpu_bmn/plan/cycle_bank_inbox.jsonl"):
        for l in open(f):
            i = l.find('"pack": "')
            if i < 0:
                continue
            p = l[i + 9:l.index('"', i + 9)]
            if p not in GAPS:
                continue
            j = l.find('"key": "'); k = l[j + 8:l.index('"', j + 8)]
            if (p, len(k) - 1) in want:
                cyc[(p, k)] = json.loads(l).get("reach") or cyc.get((p, k)) or "?"
    out = f"{D}/gaps.jsonl"; done = {}
    if os.path.exists(out):
        for l in open(out):
            r = json.loads(l); done[(r["pack"], r["key"])] = r
    print(f"{len(cyc)} bank cycles at {len(want)} gap sizes, {len(done)} already rewound, cap {cap:,}", flush=True)
    t0 = time.time()
    with open(out, "a") as f:
        for i, (p, k) in enumerate(sorted(cyc, key=lambda x: (-len(x[1]), x)), 1):
            if (p, k) in done:
                continue
            r = profile(k, cap); r["pack"] = p; r["bank_reach"] = cyc[(p, k)]
            f.write(json.dumps(r) + "\n"); f.flush(); done[(p, k)] = r
            if i % 200 == 0:
                print(f"  {i}/{len(cyc)} cycles, {time.time() - t0:.0f} s", flush=True)
    tab = collections.defaultdict(lambda: collections.Counter())
    for r in done.values():
        if (r["pack"], len(r["key"]) - 1) not in want:
            continue
        t = tab[(r["pack"], len(r["key"]) - 1)]
        t["cycles"] += 1; t["proven"] += r["complete"] and r["deals"] == 0; t["deal"] += r["deals"] > 0
        t["capped"] += not r["complete"]
        t["near"] += r["complete"] and r["deals"] == 0 and r["best_balance"] <= 2
    lines = [f"# {time.strftime('%Y-%m-%d %H:%M')} complete backward rewinding of bank cycles at gap sizes (gap_proofs.py)",
             f"# {'pack':18s} {'n':>3} {'cycles':>7} {'proven unreachable':>18} {'reach a deal':>12} {'capped':>6} {'within 2 cards':>14}"]
    for (p, n), t in sorted(tab.items()):
        lines.append(f"  {p:18s} {n:>3} {t['cycles']:>7} {t['proven']:>18} {t['deal']:>12} {t['capped']:>6} {t['near']:>14}")
    open(f"{D}/gaps_summary.txt", "w").write("\n".join(lines) + "\n")
    print("\n".join(lines), flush=True)


if __name__ == "__main__":
    main()

"""Jump test (2026-12-26): from every position of the 4 new-frame cycles, insert 4 blanks (all in one hand, or 2 + 2), size +4,
play and key. A family may skip a size (grow_frame.py found nothing at 32 and 38). Every cycle met goes to the bank inbox.
Run from the project root: python -u gpu_bmn/plan/newframe/grow_jump.py [PROCS]"""
import json, multiprocessing as mp, sys, time, collections
sys.path.insert(0, "gpu_bmn"); sys.path.insert(0, "gpu_bmn/plan"); sys.path.insert(0, "gpu_bmn/plan/newframe")
import grow_frame as g, cycle_bank

ins2 = lambda h: {w for t in g.ins(h) for w in g.ins(t)}
ins4 = lambda h: {w for t in ins2(h) for w in ins2(t)}

if __name__ == "__main__":
    procs = int(sys.argv[1]) if len(sys.argv) > 1 else 3
    bank = set()
    with open(cycle_bank.BANK) as f:
        for l in f:
            if '"AAAAJJJJKKKKQQQQ"' in l: bank.add(json.loads(l)["key"])
    start = [l.split()[0] for l in open("./results/new_frame_20261225/cycles.txt") if "/" in l]
    seen = set(start)
    with mp.Pool(procs) as pool:
        for k in start:
            t0 = time.time(); cs = set()
            for a, b in g.positions(k):
                cs |= {u + "/" + b for u in ins4(a)} | {a + "/" + v for v in ins4(b)} | {u + "/" + v for u in ins2(a) for v in ins2(b)}
            cs = sorted(cs); res = collections.Counter()
            for c, r in zip(cs, pool.imap(g.job, cs, chunksize=256)):
                if not r: res["dies"] += 1; continue
                key = r[0]
                if key in seen: res["known"] += 1; continue
                seen.add(key); cycle_bank.add("AAAAJJJJKKKKQQQQ", key, "grow_jump_20261226")
                if key in bank: res["bank"] += 1
                else: res["NEW"] += 1; g.log(f"  JUMP NEW n={len(key) - 1} tricks {r[1]} smallest {r[2]}: {key}")
            g.log(f"jump +4 from n={len(k) - 1} ({k}): {len(cs):,} candidates, {dict(res)}, {time.time() - t0:.0f} s")

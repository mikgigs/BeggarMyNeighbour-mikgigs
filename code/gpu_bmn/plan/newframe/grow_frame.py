"""Cheap growth of the new-frame cycles (2026-12-26).
Start: the 4 cycles of results/new_frame_20261225/cycles.txt (34, 36). For every position on a cycle (leader's hand first),
insert one blank into each hand at every place (size +2), or delete one blank from each hand (size -2), play the result
and key the cycle it lies on or leads into. New full-pack cycles become the next frontier; walk up to 52 and down to 24.
Not exhaustive: finds the family if it grows by blanks, proves nothing about absence. Every cycle met goes to the bank inbox.
Run from the project root: python -u gpu_bmn/plan/newframe/grow_frame.py [PROCS]   Resumable: grow_frame.state.json"""
import json, multiprocessing as mp, os, sys, time
sys.path.insert(0, "gpu_bmn"); sys.path.insert(0, "gpu_bmn/plan")
import process_skeleton as ps, cycle_bank

D = "gpu_bmn/plan/newframe"; ST = f"{D}/grow_frame.state.json"; LOG = f"{D}/grow_frame.log"
FULL = "AAAAJJJJKKKKQQQQ"
ins = lambda h: {h[:i] + "-" + h[i:] for i in range(len(h) + 1)}
dels = lambda h: {h[:i] + h[i + 1:] for i, c in enumerate(h) if c == "-"}


def log(m):
    with open(LOG, "a") as f: f.write(time.strftime("%m-%d %H:%M:%S ") + m + "\n")
    print(m, flush=True)


def positions(key):
    x, y = key.split("/"); st = ps.loop_of((x, y, 0))
    return {(a, b) if q == 0 else (b, a) for a, b, q in st}


def cands(key, up):
    out = set(); f = ins if up else dels
    for a, b in positions(key):
        for u in f(a):
            for v in f(b):
                if u and v: out.add(u + "/" + v)
        for u in {w for t in f(a) for w in f(t)}:      # two blanks into (or out of) one hand: the 34 -> 36 step of the family
            if u: out.add(u + "/" + b)
        for v in {w for t in f(b) for w in f(t)}:
            if v: out.add(a + "/" + v)
    return out


def job(c):
    x, y = c.split("/"); r = cycle_bank.keyinfo(x, y)
    return r


def save(s):
    for i in range(30):
        try:
            json.dump(s, open(ST + ".part", "w")); os.replace(ST + ".part", ST); return
        except PermissionError:
            time.sleep(2)
    raise


def main():
    procs = int(sys.argv[1]) if len(sys.argv) > 1 else 4
    s = json.load(open(ST)) if os.path.exists(ST) else None
    if not s:
        start = [l.split()[0] for l in open("./results/new_frame_20261225/cycles.txt") if "/" in l]
        keys = [cycle_bank.keyinfo(*k.split("/")) for k in start]
        s = dict(known={k[0]: [len(k[0]) - 1, k[1], k[2]] for k in keys}, todo=[[k[0], 1] for k in keys] + [[k[0], 0] for k in keys], done=[])
        save(s)
    bank = set()
    with open(cycle_bank.BANK) as f:
        for l in f:
            if '"AAAAJJJJKKKKQQQQ"' in l: bank.add(json.loads(l)["key"])
    log(f"bank: {len(bank):,} full-pack cycles")
    log(f"start: {len(s['known'])} cycles known, {len(s['todo'])} expansions to do, {procs} procs")
    with mp.Pool(procs) as pool:
        while s["todo"]:
            key, up = s["todo"].pop(0); n = len(key) - 1
            if [key, up] in s["done"] or (up and n >= 52) or (not up and n <= 24):
                continue
            t0 = time.time(); cs = sorted(cands(key, up)); new = 0; other = 0
            for c, r in zip(cs, pool.imap(job, cs, chunksize=64)):
                if not r: continue
                k, tr, sm, cl = r; pack = "".join(sorted(ch for ch in k if ch not in "-/"))
                if k in s["known"]: continue
                s["known"][k] = [len(k) - 1, tr, sm]
                cycle_bank.add(pack, k, "grow_frame_20261226")
                if k in bank:
                    other += 1
                elif pack == FULL:
                    new += 1; s["todo"] += [[k, 1], [k, 0]]
                    log(f"  NEW n={len(k) - 1} tricks {tr} smallest {sm}: {k}")
                else:
                    other += 1
            s["done"].append([key, up]); save(s)
            log(f"{'up' if up else 'down'} from n={n} ({key}): {len(cs):,} candidates, {new} new full-pack cycles, {other} already in the bank, "
                f"{time.time() - t0:.0f} s; todo {len(s['todo'])}")
    by = {}
    for k, (n, tr, sm) in s["known"].items(): by.setdefault(n, []).append(tr)
    log("finished; cycles known by size: " + ", ".join(f"{n}: {len(v)}" for n, v in sorted(by.items())))


if __name__ == "__main__":
    main()

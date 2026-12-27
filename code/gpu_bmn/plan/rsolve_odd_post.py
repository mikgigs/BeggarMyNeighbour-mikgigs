"""Post-processing of rsolve_odd hits (2026-11-17): distinct cycles per run, new vs bank, one blank inserted or removed
into the even neighbours, complete rewinding there (deals = infinite deals of the reduced pack). One process.
Usage (project root): python -u gpu_bmn/plan/rsolve_odd_post.py TAG [TAG ...]   (TAG = PACK_SIZE, e.g. JJJJKKKKAAAA_43)
Writes rsolve_odd/<TAG>.post.txt and the deals to rsolve_odd/<TAG>.deals_<n>.txt; banks every cycle (source rsolve_odd_20261117)."""
import glob, json, os, sys
sys.path.insert(0, "gpu_bmn"); sys.path.insert(0, "gpu_bmn/plan")
import process_skeleton as ps
from cycle_bank import add
D = "gpu_bmn/plan/rsolve_odd"
bank = set()
for f in ("gpu_bmn/plan/cycle_bank.jsonl", "gpu_bmn/plan/cycle_bank_inbox.jsonl"):
    for l in open(f):
        j = l.find('"key": "')
        if j >= 0:
            bank.add(l[j + 8:l.index('"', j + 8)])
def key(st): return min("/".join(ps.norm(s)) for s in st)
for tag in sys.argv[1:]:
    pack = "".join(sorted(tag.split("_")[0])); z = int(tag.split("_")[1])
    cyc = {}
    for f in glob.glob(f"{D}/{tag}_*.infinite.txt") + glob.glob(f"{D}/def_{tag}_*.infinite.txt"):
        for l in open(f):
            if "/" in l:
                a, b = l.split()[0].split("/"); st = ps.loop_of((a, b, 0))
                if st: cyc.setdefault(key(st), st)
    new = [k for k in cyc if k not in bank]
    grown = {}
    for k in cyc:
        a, b = k.split("/")
        for side in (0, 1):
            h = (a, b)[side]
            for hh in {h[:i] + "-" + h[i:] for i in range(len(h) + 1)} | {h[:i] + h[i + 1:] for i in range(len(h)) if h[i] == "-"}:
                p = (hh, b, 0) if side == 0 else (a, hh, 0)
                st = ps.loop_of(p)
                if st: grown.setdefault(key(st), st)
    lines = [f"{tag}: {len(cyc)} distinct cycles, {len(new)} not in the bank; even neighbours: {len(grown)} cycles"]
    for k in cyc: add(pack, k, "rsolve_odd_20261117")
    by = {}
    for k, st in grown.items():
        add(pack, k, "rsolve_odd_grow_20261117")
        n = len(k) - 1; d, complete = ps.rewind(st, n // 2, 1e9)
        d = {x for x in d if ps.loop_of((x[:n // 2], x[n // 2:], 0))}
        r = by.setdefault(n, [0, 0, set(), 0]); r[0] += 1; r[1] += bool(d); r[2] |= d; r[3] += (not complete)
    for n, (c, reach, deals, cut) in sorted(by.items()):
        lines.append(f"  size {n}: {c} cycles, {reach} reachable, {len(deals)} infinite deals, {cut} rewinds capped")
        if deals:
            open(f"{D}/{tag}.deals_{n}.txt", "w").write("".join(f"{x[:n // 2]}/{x[n // 2:]}\n" for x in sorted(deals)))
    open(f"{D}/{tag}.post.txt", "w").write("\n".join(lines) + "\n"); print("\n".join(lines), flush=True)

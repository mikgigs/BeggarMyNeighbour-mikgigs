"""Export the cycle bank (cycle_bank.jsonl + cycle_bank_inbox.jsonl) as compact gz parts for the git repository
(2026-11-20), so that the bank can be checked for missing cycles independently.
One line per distinct cycle: key pack n tricks reach  (key = cycle_bank key, smallest position, leader first;
reach yes/no/odd/unknown; tricks '-' if only known from the inbox). Parts of at most PART lines, sorted by n, pack, key.
Usage (project root): python -u gpu_bmn/plan/export_cycle_bank.py OUTDIR"""
import gzip, json, os, sys, time
OUT = sys.argv[1]; os.makedirs(OUT, exist_ok=True); PART = 1_500_000
RANK = {"yes": 3, "no": 2, "odd": 1}
bank = {}; t0 = time.time(); n_in = 0
for fn in ("gpu_bmn/plan/cycle_bank.jsonl", "gpu_bmn/plan/cycle_bank_inbox.jsonl"):
    for l in open(fn, encoding="utf-8"):
        try: r = json.loads(l)
        except ValueError: continue
        k = r.get("key"); p = "".join(sorted(r.get("pack", "")))
        if not k or "/" not in k: continue
        n_in += 1
        if n_in % 2_000_000 == 0: print(f"{n_in:,} records, {len(bank):,} cycles, {time.time()-t0:.0f} s", flush=True)
        rc = str(r.get("reach")); rc = rc if rc in RANK else "unknown"
        e = bank.get((p, k))
        T = r.get("tricks")
        if e is None: bank[(p, k)] = [r.get("n") or len(k) - 1, T, rc]
        else:
            if e[1] is None and T is not None: e[1] = T
            if RANK.get(rc, 0) > RANK.get(e[2], 0): e[2] = rc
print(f"read {n_in:,} records -> {len(bank):,} distinct cycles, {time.time()-t0:.0f} s", flush=True)
# 2026-11-20: complete rewinds recorded elsewhere but not yet in the bank (gap_proofs, closure and rewind runs):
# a rewind with an equal deal -> yes, a complete rewind without one -> no. Only "unknown" labels are changed.
import glob as _g
fixed = 0
for fn in _g.glob("gpu_bmn/plan/**/*.jsonl", recursive=True):
    if os.path.basename(fn).startswith("cycle_bank") or os.path.getsize(fn) > 500e6: continue
    with open(fn, encoding="utf-8") as fh:
        if '"complete"' not in fh.readline(): continue
        fh.seek(0)
        for l in fh:
            try: r = json.loads(l)
            except ValueError: continue
            k = r.get("cycle") or r.get("key")
            if not k or "/" not in k or "complete" not in r: continue
            e = bank.get(("".join(sorted(c for c in k if c not in "-/")), k))
            if e is None or e[2] != "unknown": continue
            v = "yes" if (r.get("deals") or 0) > 0 else ("no" if r["complete"] else None)
            if v: e[2] = v; fixed += 1
print(f"reach labels set from rewind files: {fixed:,}", flush=True)
rows = sorted(bank.items(), key=lambda kv: (kv[1][0], kv[0][0], kv[0][1]))
idx = []
for i in range(0, len(rows), PART):
    ch = rows[i:i + PART]; f = f"{OUT}/bank_{i // PART:02d}.txt.gz"
    with gzip.open(f, "wt", encoding="utf-8", newline="\n", compresslevel=9) as g:
        g.write("# key pack n tricks reach\n")
        for (p, k), (n, T, rc) in ch: g.write(f"{k} {p or '-'} {n} {T if T is not None else '-'} {rc}\n")
    idx.append(f"{os.path.basename(f)} {len(ch)} n={ch[0][1][0]}..{ch[-1][1][0]} {os.path.getsize(f)/1e6:.1f}MB")
    print(idx[-1], flush=True)
open(f"{OUT}/INDEX.txt", "w", newline="\n").write(f"# {len(bank):,} distinct cycles, exported {time.strftime('%Y-%m-%d %H:%M')}\n" + "\n".join(idx) + "\n")

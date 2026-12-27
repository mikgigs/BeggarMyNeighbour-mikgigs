"""Merge (2026-12-26) results/new_frame_20261225/deals_34.txt + deals_36.txt into the master,
and their 4 cycles (cycles.txt) into the cycle bank. Run from the project root."""
import json, os, sys, time
sys.path.insert(0, "gpu_bmn"); sys.path.insert(0, "gpu_bmn/plan")
import cpu_jobs, cycle_bank

R = "./results/new_frame_20261225"
TAG = "newframe_20261225"
NOTE = ("**New frame from census 34 (2026-12-25):** source `" + TAG + "` marks courts=4 deals of the skeleton "
        "*JQJKKJ/*QAQ*A*QJ (frame *J|_|_/*QAQ*A*QJ), found from the 2 extra cycles of the m0>=3 census at 34 and the 2 at 36, "
        "rewound completely; each replayed to an exact repeat.")

rows = set()
for n in (34, 36):
    for l in open(f"{R}/deals_{n}.txt"):
        l = l.strip()
        if "/" in l and not l.startswith("#"):
            d = l.split()[0]
            x, y = d.split("/")
            assert len(x) == len(y) == n // 2 and all((x + y).count(c) == 4 for c in "JQKA"), d
            rows.add((4, n, d))
print("deals listed", len(rows), flush=True)

# bank: key the 4 cycles, compare
cyc = []
for l in open(f"{R}/cycles.txt"):
    if "/" in l:
        x, y = l.split()[0].split("/")
        k = cycle_bank.keyinfo(x, y)
        assert k, l
        cyc.append(("".join(sorted(c for c in x + y if c != "-")), len(x) + len(y), k))
print("cycles keyed", [(n, k[0], k[1:]) for _, n, k in cyc], flush=True)
want = {(p, k[0]) for p, _, k in cyc}
have = set()
with open(cycle_bank.BANK) as f:
    for l in f:
        if '"JJJJ' in l or "AAAA" in l:
            e = json.loads(l)
            if (e["pack"], e["key"]) in want:
                have.add((e["pack"], e["key"]))
print("cycles already in bank", len(have), flush=True)

LOCK = "ALL_INFINITE_DECKS_MASTER.lock"
while True:
    try:
        os.mkdir(LOCK); break
    except FileExistsError:
        time.sleep(5)
try:
    added, total = cpu_jobs.merge(sorted(rows), TAG, NOTE)
finally:
    os.rmdir(LOCK)
print(f"master: {len(rows)} listed, {added} added, now {total:,}", flush=True)

new = 0
with open(cycle_bank.BANK, "a", newline="\n") as f:
    for p, n, k in cyc:
        if (p, k[0]) not in have:
            f.write(json.dumps(dict(pack=p, n=n, key=k[0], tricks=k[1], smallest=k[2], closest=k[3], reach="yes",
                                    sources=[f"linux:results/new_frame_20261225/cycles.txt", TAG])) + "\n")
            have.add((p, k[0])); new += 1
print("bank: added", new, flush=True)

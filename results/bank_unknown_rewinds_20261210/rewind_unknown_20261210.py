"""Complete rewinds of the 1,841 even-size 'unknown' bank cycles (2026-12-10, after the bank sync).
Input: repo code/linux/bank_sync/bank_unknown_to_rewind_2026-12-10.txt (key pack n tricks reach), largest size first.
Each cycle: census17/reach_job.job (process_skeleton.rewind, 1800 s cap), half = n // 2.
Outputs (gpu_bmn/plan/rewind_unknown_20261210/), resumable (done keys are skipped on restart):
  rewinds.txt  "key pack n complete|cut ndeals secs"     deals.txt "deal key"     progress.log
Labels go to the bank inbox (complete: yes if deals else no; cut: none).
Usage (project root): python -u gpu_bmn/plan/rewind_unknown_20261210.py WORKERS"""
import os, sys, time
from multiprocessing import Pool
sys.path.insert(0, os.path.abspath("gpu_bmn")); sys.path.insert(0, os.path.abspath("gpu_bmn/plan")); sys.path.insert(0, os.path.abspath("gpu_bmn/plan/census17"))
import reach_job, cycle_bank
SRC = "./code/linux/bank_sync/bank_unknown_to_rewind_2026-12-10.txt"
W = "gpu_bmn/plan/rewind_unknown_20261210"


def job(x):
    k, p, n = x
    k2, st, ok = reach_job.job((k, n // 2))
    return k, p, n, st, ok


if __name__ == "__main__":
    os.makedirs(W, exist_ok=True)
    rows = [l.split()[:3] for l in open(SRC) if l.strip() and not l.startswith("#")]
    rows = sorted(((k, p, int(n)) for k, p, n in rows), key=lambda r: -r[2])
    done = {l.split()[0] for l in open(f"{W}/rewinds.txt")} if os.path.exists(f"{W}/rewinds.txt") else set()
    todo = [r for r in rows if r[0] not in done]
    fr, fd, fl = open(f"{W}/rewinds.txt", "a"), open(f"{W}/deals.txt", "a"), open(f"{W}/progress.log", "a")
    def say(m):
        line = f"{time.strftime('%m-%d %H:%M:%S')} {m}"; print(line, flush=True); fl.write(line + "\n"); fl.flush()
    say(f"start: {len(rows)} cycles, {len(done)} done, {len(todo)} to do, {sys.argv[1]} workers")
    i = nd = ny = nc = 0; t0 = time.time()
    with Pool(int(sys.argv[1])) as pool:
        for k, p, n, st, ok in pool.imap_unordered(job, todo, chunksize=1):
            i += 1; comp = st.startswith("complete")
            fr.write(f"{k} {p} {n} {st.split()[0]} {len(ok)} {st.split()[1] if ' ' in st else ''}\n"); fr.flush()
            for d in ok: fd.write(f"{d} {k}\n")
            fd.flush(); nd += len(ok); ny += bool(ok); nc += not comp
            if comp: cycle_bank.add(p, k, "rewind_unknown_20261210", "yes" if ok else "no")
            if i % 25 == 0 or i == len(todo):
                say(f"{i}/{len(todo)} (size {n}), reachable {ny}, deals {nd}, cut {nc}, {time.time() - t0:.0f} s")
    say("finished")

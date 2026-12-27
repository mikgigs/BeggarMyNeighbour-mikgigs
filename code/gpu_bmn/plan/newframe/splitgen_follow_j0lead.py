# splitgen_follow_j0lead (2026-12-27): splitgen_follow with the CPU engine lazycensus22fw_j0lead_p.exe; J0LEAD=1 comes in CFLAGS (g37 = g36 + FOLLOW)
"""splitgen_follow (2026-12-26, post-paper HJ- runs) = splitgen with the progress engines: CPU lazycensus22fw_j0lead_p.exe
(reporter line every 60 s), GPU g37.exe (gcensus37 = g36 + FOLLOW, nodes/cycles in the 60-s line). FOLLOW comes from env.
Census 22f (smallest hand m0 >= 3, flags of linux/census_lazy/lazycensus22f.c) of one size, CPU and GPU as SEPARATE processes sharing
one folder (2026-12-09: the 52 run with the CPU; the GPU joins after the gcensus35 port).
Units: the 22f unit list (at 48 the work sits at the end of each tail block JJ, QJ, KJ, AJ; JJ ~55 %).
  cpu: takes ranges from the END of the free units (light AJ/KJ first), pieces <= BMAX[cpu] units
  gpu: takes ranges from the START (heavy JJ/QJ), pieces <= BMAX[gpu] units
A piece is claimed (c<a>_<b>.<w>) before it runs and saved as p<a>_<b>.<w>.out when it ends; the claim is then removed.
At start a worker removes its own old claims (a piece cut by a stop is redone). Live progress: current.<w>.err.
The worker that finds no free and no claimed units merges (lock file) -> v22f_<N>_split.txt, bank compare, rewinds.
Usage (project root): python -u gpu_bmn/plan/census22f/split52.py N cpu|gpu"""
import os, subprocess, sys, time
# splitgen: split52 with the census flags from env CFLAGS ("K=V K=V ...") and a tag (folder gpu_bmn/plan/<tag>)
# usage: CFLAGS="..." python -u gpu_bmn/plan/census22f/splitgen.py N cpu|gpu TAG
TAG = sys.argv[3]; D = f"gpu_bmn/plan/{TAG}"; os.makedirs(D, exist_ok=True)
N = int(sys.argv[1]); WK = sys.argv[2]
W = f"{D}/n{N}"; os.makedirs(W, exist_ok=True)
TARGET = 600.0; BMAX = {"cpu": 500, "gpu": 500}
CF = dict(kv.split("=", 1) for kv in os.environ["CFLAGS"].split())
BASE = dict({k: v for k, v in os.environ.items() if k not in ("PRE3", "GRAM", "TAILJ", "J0CUT", "JSEQ", "JRUN", "JALL", "JCC", "CC2", "M0MIN", "M0MAX", "COURTS", "PREFIX")}, **CF)
EXE = {"gpu": (os.path.abspath("gpu_bmn/plan/gcensus/g37.exe"), dict(BASE, GC_POOL="20000000", GC_BUDGET="1000000")),
       "cpu": (os.path.abspath("gpu_bmn/plan/census22f/lazycensus22fw_j0lead_p.exe"), dict(BASE, OMP_NUM_THREADS=os.environ.get("CTHREADS", "20"), PATH="C:/msys64/mingw64/bin;" + os.environ.get("PATH", "")))}


def rm(f):
    for i in range(60):   # a sync client may hold a fresh file for a moment (WinError 32): retry
        try: os.remove(f); return
        except FileNotFoundError: return
        except PermissionError: time.sleep(1)
    os.remove(f)


def log(m):
    line = f"{time.strftime('%m-%d %H:%M:%S')} {m}"
    print(line, flush=True)
    with open(f"{D}/split{N}.log", "a") as f:
        f.write(line + "\n")


def scan():
    done, claim = [], []
    for f in os.listdir(W):
        if f.startswith("p") and f.endswith(".out"):
            a, b = f[1:].split(".")[0].split("_"); done.append((int(a), int(b), f))
        elif f.startswith("c") and "_" in f:
            a, b = f[1:].split(".")[0].split("_"); claim.append((int(a), int(b), f))
    return sorted(done), sorted(claim)


nj = int(subprocess.run([EXE["cpu"][0], str(N), "0", "0"], env=EXE["cpu"][1], capture_output=True, text=True).stdout.split()[1])


def free_ranges():
    done, claim = scan(); busy = sorted([(a, b) for a, b, f in done + claim]); out = []; pos = 0
    for a, b in busy:
        if a > pos: out.append([pos, a])
        pos = max(pos, b)
    if pos < nj: out.append([pos, nj])
    return out, claim


def take(B):
    fr, claim = free_ranges()
    if not fr: return None, claim
    if WK == "cpu": lo, hi = fr[-1]; a, b = max(lo, hi - B), hi
    else: lo, hi = fr[0]; a, b = lo, min(hi, lo + B)
    open(f"{W}/c{a}_{b}.{WK}", "w").close()
    return (a, b), claim


def merge_post():
    try: fd = os.open(f"{W}/merge.lock", os.O_CREAT | os.O_EXCL)
    except FileExistsError: return
    os.close(fd)
    done, claim = scan(); U = {}; C = []; secs = {"gpu": 0.0, "cpu": 0.0}; pos = 0
    for a, b, f in done:
        if a != pos: log(f"STOPPED: pieces do not tile the units at {pos}"); sys.exit(1)
        pos = b
        for l in open(f"{W}/{f}"):
            x = l.split()
            if x and x[0] == "U":
                v = U.setdefault(x[1], [0, 0, 0, 0, 0])
                for i in range(5): v[i] += int(x[2 + i])
            elif x and x[0] == "C": C.append(l)
            elif x and x[0] == "TOTAL": secs[f.split(".")[1]] += float(l.rsplit(";", 1)[1].split()[0])
    if pos != nj: log(f"STOPPED: pieces end at {pos} of {nj}"); sys.exit(1)
    T = [sum(v[i] for v in U.values()) for i in range(5)]
    out = f"{D}/{TAG}_{N}_split.txt"
    with open(out, "w") as o:
        o.write(f"# census {TAG} [{os.environ['CFLAGS']}] size {N}, {len(done)} pieces, GPU {secs['gpu']:.0f} s + CPU {secs['cpu']:.0f} s\n")
        for k in sorted(U): o.write("U " + k + " " + " ".join(map(str, U[k])) + "\n")
        o.writelines(C)
        o.write(f"TOTAL n={N} positions {T[0]} cycles {T[1]} smaller {T[2]} end {T[3]} cap {T[4]}\n")
    log(f"size {N} MERGED: cycles {T[1]:,}, leaves {T[0]:,}; piece time GPU {secs['gpu']:.0f} s, CPU {secs['cpu']:.0f} s")
    r = subprocess.run([sys.executable, "gpu_bmn/plan/census19/bankcmp.py", out, f"{TAG}_{N}", "JJJJQQQQKKKKAAAA" if CF.get("COURTS", "4") == "4" else "JJJQQQKKKAAA"], capture_output=True, text=True)
    log(f"size {N} bank: {r.stdout.strip()} {r.stderr[-300:]}")
    new = [l.strip() for l in open(out + ".new.txt") if l.strip()]
    if new:
        sys.path.insert(0, os.path.abspath("gpu_bmn/plan")); sys.path.insert(0, os.path.abspath("gpu_bmn/plan/census17"))
        import cycle_bank, reach_job
        from multiprocessing import Pool
        nd = 0
        with Pool(4) as p, open(f"{W}/reach.txt", "w") as rr, open(f"{W}/deals.txt", "w") as dd:
            for k, st, ok in p.imap_unordered(reach_job.job, [(k, N // 2) for k in new]):
                rr.write(f"{k} {st} {len(ok)} {' '.join(ok)}\n"); rr.flush(); nd += len(ok)
                for x in ok: dd.write(f"{x} {k}\n")
                if st.startswith("complete"):
                    cycle_bank.add("JJJJQQQQKKKKAAAA" if CF.get("COURTS", "4") == "4" else "JJJQQQKKKAAA", k, f"{TAG}_{N}_rewind", "yes" if ok else "no")
        log(f"size {N} rewinds: {len(new)} new cycles, equal deals {nd} (n{N}/reach.txt, deals.txt)")
    log(f"size {N} split run finished")


if __name__ == "__main__":
    for f in os.listdir(W):
        if f.startswith("c") and f.endswith("." + WK): rm(f"{W}/{f}")
    fr, cl = free_ranges()
    log(f"start {WK}: size {N}, {nj} units, free ranges {fr}, claims of others {[(a, b) for a, b, f in cl]}")
    exe, env = EXE[WK]; B = 20; t0 = time.time()
    while True:
        r, claim = take(B)
        if not r:
            if claim: log(f"size {N} {WK}: nothing free; waiting is not my job, other worker holds {[(a, b) for a, b, f in claim]}"); break
            merge_post(); break
        a, b = r; t = time.time()
        with open(f"{W}/current.{WK}.err", "w") as ef:
            p = subprocess.run([exe, str(N), str(a), str(b)], env=env, stdout=subprocess.PIPE, stderr=ef, text=True)
        if p.returncode != 0 or "TOTAL" not in p.stdout:
            log(f"STOPPED: {WK} piece {a}..{b} failed (rc {p.returncode}): {open(f'{W}/current.{WK}.err').read()[-300:]}")
            rm(f"{W}/c{a}_{b}.{WK}"); sys.exit(1)
        open(f"{W}/p{a}_{b}.{WK}.out", "w").write(p.stdout); rm(f"{W}/c{a}_{b}.{WK}")
        dt = time.time() - t; cyc = p.stdout.strip().splitlines()[-1].split("cycles ")[1].split()[0]
        B = max(1, min(BMAX[WK], 4 * B, int(B * TARGET / max(dt, 1.0))))
        done = sum(y - x for x, y, f in scan()[0])
        log(f"size {N} {WK}: units {a}..{b} in {dt:.0f} s, cycles {cyc}, next piece {B} | {done}/{nj} units done")
    log(f"size {N} {WK}: worker ends, {time.time() - t0:.0f} s")

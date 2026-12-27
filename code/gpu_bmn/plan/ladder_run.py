"""Minimal-hand ladder driver, resumable. GPU: run only when the GPU is free.

One step = (N cards, PACK of courts, smallest hand m). Parts = (small hand S of exactly m cards, big-hand tail T):
  S passes the pile-tail lemma (5+ cards: ends with court X + PEN(X) blanks; 2-4 cards: a suffix of such a pile),
  T is a court of the pack + PEN blanks. Parts that the pack cannot fill are dropped. Biggest part first.
Per part: prefixes from gen_prefixes.py (depth 16) into a temporary folder outside the repository (files are ~10 MB each,
deleted after the part), then minhand_enum5 PREFIXFILE CAP HITS. Hits (cycles, from their smallest junction) are kept
in gpu_bmn/plan/ladder/<N>_<PACK>_m<m>/<S>_<T>.txt; finished parts in done.txt; a stopped part resumes from the
chunk in its .progress file (hits appended; duplicates removed when merging).
Usage (project root): python -u gpu_bmn/plan/ladder_run.py N PACK M [--dry]
  --dry: list the parts and their sizes, write parts.txt, run nothing.
"""
import itertools, os, re, subprocess, sys
ROOT = os.path.abspath("."); GPU = os.path.join(ROOT, "gpu_bmn")
sys.path.insert(0, GPU)
from squeeze import part_counts, size          # squeeze changes the working directory on import
os.chdir(ROOT)

PEN = {"J": 1, "Q": 2, "K": 3, "A": 4}
CAP = 20000
TMP = os.path.join(os.path.expanduser("~"), "bmn_ladder_tmp")


def tail_ok(h, courts):
    for X in courts:
        pile = X + "-" * PEN[X]
        if len(h) >= 5 and h.endswith(pile):
            return True
        if len(h) < 5 and (pile.endswith(h) or h.endswith(pile)):
            return True
    return len(h) < 5 and set(h) == {"-"} and len(h) <= 4 and False   # all-blank hands cannot be on a cycle


def parts(N, pack, m):
    courts = sorted(set(pack), key="JQKA".index)
    out = []
    for t in itertools.product("-" + "".join(courts), repeat=m):
        S = "".join(t)
        if not tail_ok(S, courts):
            continue
        for X in courts:
            T = X + "-" * PEN[X]
            cnt, L = part_counts(N, pack, S, T)
            if min(cnt.values()) < 0 or L < 0:
                continue
            out.append((size(cnt, L), S, T))
    out.sort(reverse=True)
    return out


def main():
    N, pack, m = int(sys.argv[1]), sys.argv[2], int(sys.argv[3]); dry = "--dry" in sys.argv
    d = os.path.join(ROOT, "gpu_bmn", "plan", "ladder", f"{N}_{pack}_m{m}"); os.makedirs(d, exist_ok=True)
    ps = parts(N, pack, m)
    if "--only" in sys.argv:   # 2026-11-30: one part "S T" (e.g. --only Q-- Q--), timed alone
        i = sys.argv.index("--only"); ps = [p for p in ps if p[1] == sys.argv[i + 1] and p[2] == sys.argv[i + 2]]
    with open(os.path.join(d, "parts.txt" if "--only" not in sys.argv else "parts_only.txt"), "w") as f:
        for n, S, T in ps:
            f.write(f"{S} {T} {n:.4g}\n")
    print(f"N={N} {pack} m={m}: {len(ps)} parts, {sum(p[0] for p in ps):.4g} positions before prefix pruning", flush=True)
    if dry:
        return
    os.makedirs(TMP, exist_ok=True)
    donef = os.path.join(d, "done.txt")
    done = set(l.split()[0] + " " + l.split()[1] for l in open(donef)) if os.path.exists(donef) else set()
    for i, (n, S, T) in enumerate(ps, 1):
        if f"{S} {T}" in done:
            continue
        name = f"{S}_{T}".replace("-", "b")
        hits = os.path.join(d, name + ".txt"); pre = os.path.join(TMP, f"{N}_{pack}_m{m}_{name}.pre")
        start = 0
        if os.path.exists(hits + ".progress"):
            mm = re.match(r"chunk (\d+) of (\d+)", open(hits + ".progress").read())
            if mm:
                start = int(mm.group(1))
        if not os.path.exists(pre):
            subprocess.run([sys.executable, os.path.join(GPU, "gen_prefixes.py"), str(N), pack, S, T, "16", pre], check=True,
                           stdout=subprocess.DEVNULL)
        print(f"[{i}/{len(ps)}] {S} / {T}: {n:.4g} positions, start chunk {start}", flush=True)
        args = [os.path.join(GPU, "minhand_enum5.exe"), pre, str(CAP), hits] + ([str(start)] if start else [])
        r = subprocess.run(args, capture_output=True, text=True)
        if r.returncode != 0:
            print(f"  minhand_enum5 failed ({r.returncode}): {r.stderr.strip()[-300:]}", flush=True); sys.exit(1)
        res = r.stdout.strip().splitlines()[-1] if r.stdout.strip() else ""
        with open(donef, "a") as f:
            f.write(f"{S} {T} {res}\n")
        print(f"  {res}", flush=True)
        os.remove(pre)


if __name__ == "__main__":
    main()

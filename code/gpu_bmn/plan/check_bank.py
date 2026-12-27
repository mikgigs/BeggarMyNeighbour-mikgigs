"""Check positions against the exported cycle bank (2026-11-20, for the second machine).

Input: a text file with one position per line, "P/Q" with P to move (extra columns and '#' lines are ignored).
Each position is played to its cycle and named by the bank key (the smallest position on the cycle, leader's hand
first), then looked up in the bank export results/cycle_bank/bank_*.txt.gz.

Output (OUT_PREFIX): _missing.txt (cycles not in the bank: key tricks input_position), _found.txt (key tricks
bank_reach), and a summary on stdout. Positions that do not lead into a cycle are counted as "no cycle".

Usage, from the repository root:
    python code/gpu_bmn/plan/check_bank.py POSITIONS.txt OUT_PREFIX [BANK_DIR]
BANK_DIR defaults to results/cycle_bank. Needs code/gpu_bmn/process_skeleton.py. Single process.
"""
import collections, glob, gzip, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE)); sys.path.insert(0, HERE)
import process_skeleton as ps


def bank_key(x, y, p=0):
    """(key, tricks) of the cycle the position lies on or leads into, or None (same rule as cycle_bank.keyinfo)."""
    st = ps.loop_of((x, y, p))
    if not st:
        return None
    lf = [((a, b) if q == 0 else (b, a)) for a, b, q in st]
    k = min(lf)
    return k[0] + "/" + k[1], len(st)


def main():
    src, out = sys.argv[1], sys.argv[2]
    bdir = sys.argv[3] if len(sys.argv) > 3 else "results/cycle_bank"
    want = {}; nocyc = 0; lines = 0
    for l in open(src, encoding="utf-8"):
        if l.startswith("#") or "/" not in l:
            continue
        pos = l.split()[0]; x, y = pos.split("/"); lines += 1
        r = bank_key(x, y)
        if r is None:
            nocyc += 1
            continue
        want.setdefault(r[0], (r[1], pos))
    print(f"{lines} positions -> {len(want)} distinct cycles, {nocyc} lead into no cycle", flush=True)
    found = {}
    parts = sorted(glob.glob(os.path.join(bdir, "bank_*.txt.gz")))
    if not parts:
        sys.exit(f"no bank parts in {bdir}")
    for f in parts:
        with gzip.open(f, "rt", encoding="utf-8") as g:
            for l in g:
                k = l.split(" ", 1)[0]
                if k in want:
                    found[k] = l.split()[4]
    with open(out + "_missing.txt", "w", newline="\n") as f:
        f.write("# key tricks input_position: cycles NOT in the bank\n")
        for k, (T, pos) in want.items():
            if k not in found:
                f.write(f"{k} {T} {pos}\n")
    with open(out + "_found.txt", "w", newline="\n") as f:
        f.write("# key tricks bank_reach\n")
        for k, rc in found.items():
            f.write(f"{k} {want[k][0]} {rc}\n")
    miss = collections.Counter(T for k, (T, _) in want.items() if k not in found)
    print(f"in bank: {len(found)} (reach labels {dict(collections.Counter(found.values()))}); "
          f"missing: {len(want) - len(found)}, by tricks {dict(sorted(miss.items()))}")


if __name__ == "__main__":
    main()

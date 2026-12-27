"""Validate minhand_enum4 (proved pruning) against minhand_enum2 (plain): same set of distinct cycles over all parts,
and both contain every known cycle with smallest hand 3. Usage: python3 validate_v4.py PACK N [DEPTH]"""
import sys, subprocess, os, json, ast
from cycles import cycle_of, canon
pack, N = sys.argv[1], int(sys.argv[2]); D = sys.argv[3] if len(sys.argv) > 3 else "10"
d = f"v4test/{pack}_{N}"; os.makedirs(d, exist_ok=True)
def keys(f):
    out = set()
    if not os.path.exists(f): return out
    for l in open(f):
        if l.split()[1] != "loop": continue
        c = cycle_of(l.split()[0], 200000)
        if c: out.add(str(canon(c)))
    return out
k2, k4 = set(), set(); g2 = g4 = 0
for S in ("Q--", "QJ-", "KJ-", "AJ-", "JJ-", "-J-"):
    for T in ("J-", "Q--", "K---", "A----"):
        tag = f"{S}_{T}".replace("-", "b")
        r = subprocess.run(["python3", "gen_prefixes.py", str(N), pack, S, T, D, f"{d}/pre_{tag}.txt"], capture_output=True, text=True).stdout
        if "impossible" in r: continue
        subprocess.run(["./minhand_enum2", str(N), pack, S, T, "20000", f"{d}/v2_{tag}.txt"], capture_output=True)
        o = subprocess.run(["./minhand_enum4", f"{d}/pre_{tag}.txt", "20000", f"{d}/v4_{tag}.txt"], capture_output=True, text=True).stdout
        k2 |= keys(f"{d}/v2_{tag}.txt"); k4 |= keys(f"{d}/v4_{tag}.txt")
known = set()
for lab, v in json.load(open("words/reduced_all.json")).items():
    if lab == f"{len(pack)//len(set(pack))}_{''.join(sorted(set(pack), key='JQKA'.index))}_{N}":
        known |= {r["key"] for r in v if r["smallest"] == 3}
print(f"{pack} N={N}: v2 cycles {len(k2)}, v4 cycles {len(k4)}, identical={k2 == k4}, known min-3 cycles {len(known)}, "
      f"all known found by v4={known <= k4}" + ("" if k2 == k4 else f" | only v2 {len(k2 - k4)} only v4 {len(k4 - k2)}"))

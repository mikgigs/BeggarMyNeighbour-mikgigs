"""Compare the cycles of one map-hunt run at 36 (lazycensus22fw FOLLOW output, C lines) with the bank.
Every cycle goes to the bank inbox (save all cycles); new ones are listed in hunt36/NEW.txt.
Usage (project root): python -u gpu_bmn/plan/newframe/hunt36_cmp.py OUTFILE WORD"""
import json, sys, time
sys.path.insert(0, "gpu_bmn"); sys.path.insert(0, "gpu_bmn/plan")
import cycle_bank
out, word = sys.argv[1], sys.argv[2]
D = "gpu_bmn/plan/newframe/hunt36"
bank = set()
with open(cycle_bank.BANK) as f:
    for l in f:
        if '"AAAAJJJJKKKKQQQQ"' in l and '"n": 36,' in l: bank.add(json.loads(l)["key"])
keys = {}
for l in open(out):
    if l.startswith("C "):
        x, y = l.split()[1].split("/"); r = cycle_bank.keyinfo(x, y)
        if r: keys[r[0]] = r[1:]
new = [k for k in keys if k not in bank]
for k in keys: cycle_bank.add("AAAAJJJJKKKKQQQQ", k, f"hunt36_{word}_20261226")
with open(f"{D}/NEW.txt", "a") as f:
    for k in new: f.write(f"{word}\t{k}\t{keys[k][0]} tricks\tsmallest {keys[k][1]}\n")
msg = f"{time.strftime('%m-%d %H:%M')} word {word}J-: {len(keys)} cycles, {len(keys) - len(new)} in the bank, {len(new)} NEW"
open(f"{D}/hunt.log", "a").write(msg + "\n"); print(msg)

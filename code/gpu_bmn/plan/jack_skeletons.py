"""Does the Jack skeleton decide reachability, outside the standard pack? (CPU, seconds per pack.)

Skeleton of a cycle = its smallest position with every card except the lowest court rank of the pack (J, or Q if the
pack has no Jacks) written as '.'. Per pack and even size: cycles with a reach flag, skeletons, skeletons holding
both reachable and unreachable cycles ('mixed'), and the cycles on mixed skeletons.
Usage (project root): python -u gpu_bmn/plan/jack_skeletons.py PACK [PACK ...]
Output appended to gpu_bmn/plan/jack_skeletons.txt
"""
import collections, json, sys

packs = sys.argv[1:]
by = {p: collections.defaultdict(list) for p in packs}
for l in open("gpu_bmn/plan/cycle_bank.jsonl"):
    for p in packs:
        if f'"pack": "{p}"' in l:
            e = json.loads(l)
            if e["reach"] in ("yes", "no"):
                by[p][e["n"]].append((e["key"], e["reach"]))
out = open("gpu_bmn/plan/jack_skeletons.txt", "a"); say = lambda s: (print(s, flush=True), out.write(s + "\n"))
for p in packs:
    low = next(r for r in "JQKA" if r in p)
    say(f"{p} (skeleton rank {low})")
    say(f"  {'n':>3} {'cycles':>7} {'reach yes':>9} {'skeletons':>9} {'mixed':>5} {'cycles on mixed':>15}")
    tot = collections.Counter()
    for n in sorted(by[p]):
        sk = collections.defaultdict(set); cnt = collections.Counter()
        for key, r in by[p][n]:
            sk["".join(c if c in low + "/" else "." for c in key)].add(r); cnt[r] += 1
        mixed = [s for s, v in sk.items() if len(v) == 2]
        onm = sum(1 for key, r in by[p][n] if "".join(c if c in low + "/" else "." for c in key) in set(mixed))
        say(f"  {n:>3} {len(by[p][n]):>7} {cnt['yes']:>9} {len(sk):>9} {len(mixed):>5} {onm:>15}")
        tot.update({"cycles": len(by[p][n]), "sk": len(sk), "mixed": len(mixed), "onm": onm})
    say(f"  all: {tot['cycles']} cycles, {tot['sk']} skeletons, {tot['mixed']} mixed, {tot['onm']} cycles on mixed")

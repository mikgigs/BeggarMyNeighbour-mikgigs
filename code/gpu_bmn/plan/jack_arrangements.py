"""How many distinct Jack arrangements do the cycles have? (Jacks are fixed points of every cycle.) CPU, one thread.

Per bank cycle (4 courts, a sample per size): the Jack skeleton of its smallest position = the two hands with every
non-Jack card written as '.', i.e. where the Jacks sit and how long the hands are. Counts distinct skeletons per
size, cycles per skeleton, and how many skeletons carry a reachable cycle. Output gpu_bmn/plan/jack_arrangements.txt.
Usage (project root): python -u gpu_bmn/plan/jack_arrangements.py [PER_SIZE]
"""
import collections, json, random, sys

per = int(sys.argv[1]) if len(sys.argv) > 1 else 20000
by = collections.defaultdict(list)
for l in open("gpu_bmn/plan/cycle_bank.jsonl"):
    if '"pack": "AAAAJJJJKKKKQQQQ"' in l:
        e = json.loads(l)
        by[e["n"]].append((e["key"], e["reach"]))
random.seed(31)
out = open("gpu_bmn/plan/jack_arrangements.txt", "w"); say = lambda s: (print(s, flush=True), out.write(s + "\n"))
say(f"{'n':>3} {'cycles':>7} {'Jack skeletons':>14} {'max cycles/skeleton':>19} {'skeletons with a reachable cycle':>32}")
for n in sorted(by):
    rows = random.sample(by[n], min(per, len(by[n])))
    sk = collections.defaultdict(list)
    for key, r in rows:
        s = "".join(c if c in "J/" else "." for c in key)
        sk[s].append(r)
    reach = sum(1 for v in sk.values() if "yes" in v)
    say(f"{n:>3} {len(rows):>7} {len(sk):>14} {max(len(v) for v in sk.values()):>19} {reach:>32}")

"""Validate dead_prefix.py: no junction position of any known cycle may have a dead big-hand prefix.
Junction = small hand S in the list, big hand to lead (big hand = mover after the trick). Usage: python3 check_dead.py K"""
import json, ast, sys, collections
from cycles import cycle_of
import importlib.util
spec = importlib.util.spec_from_file_location("dp", "dead_prefix.py"); src = open("dead_prefix.py").read().split("K = int(")[0]
ns = {}; exec(src, ns); dead = ns["dead"]
K = int(sys.argv[1]); SS = ["J-", "QJ-", "KJ-", "AJ-", "JJ-", "-J-", "Q--"]
seen = collections.Counter(); bad = []
for f in ("words/full.json", "words/reduced_all.json"):
    for v in json.load(open(f)).values():
        for r in v:
            a, b, m = ast.literal_eval(r["key"]); c = cycle_of(f"{a}/{b}" if m == 0 else f"{b}/{a}", 200000)
            for x, y, mv in c:
                big, small = (x, y) if mv == 0 else (y, x)
                if small in SS and len(big) >= K:
                    seen[small] += 1
                    if dead(small, big[:K]): bad.append((small, big))
print(f"junction positions checked (prefix {K}):", dict(seen), "| dead prefix found in a real cycle:", len(bad), bad[:3])

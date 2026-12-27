"""Check a --level 2 --skip-level1 run against known decks; print the result.

Usage: level_audit.py COURTS SIZE MAX_RUN OUTPUT LOG
A finished run must contain the class of every known deck of exactly level 2 that passes its run filter. Known classes
are sampled when there are many. Exit 1 only if the search itself looks wrong: known classes missing or hits dropped.
"""
import datetime
import json
import random
import re
import sys
from collections import deque

MASTER = "ALL_INFINITE_DECKS_MASTER.txt"
PEN = {"-": 0, "J": 1, "Q": 2, "K": 3, "A": 4}
SAMPLE = 3000


def level(deck):
    """1 if no Q/K/A gets 2 blanks paid; 2 if no K/A gets 3; otherwise 3."""
    n = len(deck) // 2
    a, b = deque(deck[:n]), deque(deck[n:])
    seen = set()
    p = 0
    lv = 1
    while a and b:
        key = ("".join(a), "".join(b), p)
        if key in seen:
            return lv
        seen.add(key)
        hands = (a, b)
        battle, to_play, court, paid = False, 1, 0, 0
        pile = []
        while to_play > 0:
            h = hands[p]
            if not h:
                break
            c = h.popleft()
            pile.append(c)
            if c == "-":
                if battle:
                    to_play -= 1
                    paid += 1
                    if court >= 3 and paid >= 3:
                        return 3
                    if court >= 2 and paid >= 2:
                        lv = 2
                else:
                    p ^= 1
            else:
                battle, to_play, court, paid = True, PEN[c], PEN[c], 0
                p ^= 1
        p ^= 1
        hands[p].extend(pile)
    return lv


def to_class(flat):
    return flat.replace("K", "H").replace("A", "H")


def max_run(flat):
    return max(len(r) for r in re.split("[JQKA]", flat))


courts, size, limit, output, log = int(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3]), sys.argv[4], sys.argv[5]
first = {}
for line in open(MASTER, encoding="utf-8"):
    if not line.startswith("#"):
        f = line.split()
        h = f[3].split("/")
        if int(f[0]) == courts and int(f[1]) == size and len(h[0]) == len(h[1]):
            flat = h[0] + h[1]
            if limit < 0 or max_run(flat) <= limit:
                first.setdefault(to_class(flat), flat)
keys = sorted(first)
random.Random(61).shuffle(keys)
checked = keys[:SAMPLE]
known = {k for k in checked if level(first[k]) == 2}

found = set()
for row in open(output):
    if row.strip():
        found.add(row.split()[1].replace("/", ""))

text = open(log, errors="replace").read()
stopped = "STOPPED at the time limit" in text
done = re.search(r"DONE .* = ([\d.]+)B games/s.*?(\d+) long finite past cap, (\d+) dropped", text)
left = re.search(r"left out: (\d+)", text)
resume = re.search(r"resume with --start (\d+)", text)
missing = known - found

problems = []
if not done:
    problems.append("no DONE line in the log")
elif int(done.group(3)):
    problems.append(f"{done.group(3)} hits dropped")
if not stopped and missing:
    problems.append(f"{len(missing)} known classes missing")

result = {
    "date": datetime.datetime.now().strftime("%Y-%m-%d %H:%M"),
    "what": f"level 2 search without Jack-only games, courts={courts} size {size}, longest blank run <= {limit if limit >= 0 else 'any'}",
    "status": "stopped at time limit" if stopped else "finished",
    "classes_found": len(found),
    "jack_only_left_out": int(left.group(1)) if left else None,
    "known_level2_classes_checked": len(known),
    "known_found": len(known & found),
    "new_of_all_known": len(found - set(first)),
    "speed_billion_per_s": float(done.group(1)) if done else None,
    "resume_start": int(resume.group(1)) if resume else None,
    "output": output,
    "problems": problems,
}
print(json.dumps(result, indent=2))
sys.exit(1 if problems else 0)

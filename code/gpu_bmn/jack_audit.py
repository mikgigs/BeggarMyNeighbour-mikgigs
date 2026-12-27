"""Check a --jack run against known decks; print the result.

Usage: jack_audit.py COURTS SIZE OUTPUT LOG [EXPECTED_CLASSES]
A finished run must contain the class of every known deck that is in the Jack-only regime; exit 1 if not,
or if EXPECTED_CLASSES is given and the count differs. A run stopped at the time limit can't be held to that.
"""
import datetime
import json
import math
import re
import sys
from collections import deque

MASTER = "ALL_INFINITE_DECKS_MASTER.txt"
PEN = {"-": 0, "J": 1, "Q": 2, "K": 3, "A": 4}


def in_regime(deck):
    """True if the game never pays a Q, K or A 2 blanks."""
    n = len(deck) // 2
    a, b = deque(deck[:n]), deque(deck[n:])
    seen = set()
    p = 0
    while a and b:
        key = ("".join(a), "".join(b), p)
        if key in seen:
            return True
        seen.add(key)
        hands = (a, b)
        pile = []
        battle, to_play, court, paid = False, 1, 0, 0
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
                    if paid >= 2 and court >= 2:
                        return False
                else:
                    p ^= 1
            else:
                battle, to_play, court, paid = True, PEN[c], PEN[c], 0
                p ^= 1
        p ^= 1
        hands[p].extend(pile)
    return True


def to_class(flat):
    return flat.replace("Q", "H").replace("K", "H").replace("A", "H")


courts, size, output, log = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3], sys.argv[4]
expected = int(sys.argv[5]) if len(sys.argv) > 5 else None

known_classes = {}
for line in open(MASTER, encoding="utf-8"):
    if not line.startswith("#"):
        f = line.split()
        h = f[3].split("/")
        if int(f[0]) == courts and int(f[1]) == size and len(h[0]) == len(h[1]):
            flat = h[0] + h[1]
            key = to_class(flat)
            if key not in known_classes:
                known_classes[key] = flat if in_regime(flat) else None
known = {k for k, v in known_classes.items() if v}

found = set()
rows = 0
for row in open(output):
    if row.strip():
        rows += 1
        turns, deck = row.split()
        flat = deck.replace("/", "")
        assert len(flat) == size and deck.index("/") == size // 2, row
        assert flat.count("-") == size - 4 * courts and flat.count("J") == courts and flat.count("H") == 3 * courts, row
        found.add(flat)
assert rows == len(found), ("duplicate classes", rows, len(found))

text = open(log, errors="replace").read()
stopped = "STOPPED at the time limit" in text
done = re.search(r"DONE .* = ([\d.]+)B games/s.*?(\d+) long finite past cap, (\d+) dropped", text)
resume = re.search(r"resume with --start (\d+)", text)
missing = known - found
members = math.factorial(3 * courts) // math.factorial(courts) ** 3

problems = []
if not done:
    problems.append("no DONE line in the log")
elif int(done.group(3)):
    problems.append(f"{done.group(3)} hits dropped")
if not stopped and missing:
    problems.append(f"{len(missing)} known classes missing")
if not stopped and expected is not None and len(found) != expected:
    problems.append(f"expected {expected} classes, found {len(found)}")

result = {
    "date": datetime.datetime.now().strftime("%Y-%m-%d %H:%M"),
    "what": f"Jack-only regime search, courts={courts} size {size}",
    "status": "stopped at time limit" if stopped else "finished",
    "classes_found": len(found),
    "decks_per_class": members,
    "decks_represented": len(found) * members,
    "new_classes": len(found - known),
    "known_classes": len(known),
    "known_found": len(known & found),
    "speed_billion_per_s": float(done.group(1)) if done else None,
    "long_regime_games_past_cap": int(done.group(2)) if done else None,
    "resume_start": int(resume.group(1)) if resume else None,
    "output": output,
    "problems": problems,
}
print(json.dumps(result, indent=2))

sys.exit(1 if problems else 0)

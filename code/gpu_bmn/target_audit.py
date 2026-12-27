"""Check a targeted courts=4 run against the master file; print the result.

Usage: target_audit.py SIZE MAX_RUN OUTPUT LOG [EXPECTED]
A finished run must contain every known deck that passes its blank-run filter; exit 1 if not, or if
EXPECTED is given and the count differs. A run stopped at the time limit can't be held to that.
"""
import datetime
import json
import re
import sys

COURTS = 4
MASTER = "ALL_INFINITE_DECKS_MASTER.txt"


def max_run(flat):
    return max((len(r) for r in re.split("[JQKA]", flat)), default=0)


size, limit, output, log = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3], sys.argv[4]
expected = int(sys.argv[5]) if len(sys.argv) > 5 else None

known = set()
for line in open(MASTER, encoding="utf-8"):
    if not line.startswith("#"):
        f = line.split()
        if int(f[0]) == COURTS and int(f[1]) == size:
            known.add(f[3].replace("/", ""))
in_filter = {d for d in known if max_run(d) <= limit}

found = set()
rows = 0
for row in open(output):
    if row.strip():
        rows += 1
        turns, deck = row.split()
        flat = deck.replace("/", "")
        assert len(flat) == size and deck.index("/") == size // 2 and max_run(flat) <= limit, row
        assert flat.count("-") == size - 4 * COURTS and all(flat.count(c) == COURTS for c in "JQKA"), row
        found.add(flat)
assert rows == len(found), ("duplicate decks", rows, len(found))

text = open(log, errors="replace").read()
stopped = "STOPPED at the time limit" in text
done = re.search(r"DONE .* = ([\d.]+)B games/s.*?(\d+) long finite past cap, (\d+) dropped, (\d+) incomplete families", text)
resume = re.search(r"resume with --start (\d+)", text)
missing = in_filter - found
new = found - known

problems = []
if not done:
    problems.append("no DONE line in the log")
elif int(done.group(3)):
    problems.append(f"{done.group(3)} hits dropped")
if not stopped and missing:
    problems.append(f"{len(missing)} known decks missing")
if not stopped and expected is not None and len(found) != expected:
    problems.append(f"expected {expected} decks, found {len(found)}")

result = {
    "date": datetime.datetime.now().strftime("%Y-%m-%d %H:%M"),
    "what": f"targeted search courts=4 size {size}, one deck per A/K family, longest blank run <= {limit}",
    "status": "stopped at time limit" if stopped else "finished",
    "infinite_found": len(found),
    "new_not_in_master": len(new),
    "known_in_filter": len(in_filter),
    "known_found": len(in_filter & found),
    "speed_billion_per_s": float(done.group(1)) if done else None,
    "long_finite_past_cap": int(done.group(2)) if done else None,
    "incomplete_families": int(done.group(4)) if done else None,
    "resume_start": int(resume.group(1)) if resume else None,
    "output": output,
    "problems": problems,
}
print(json.dumps(result, indent=2))

sys.exit(1 if problems else 0)

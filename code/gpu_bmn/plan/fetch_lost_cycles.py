"""Fetch lost cycles: scan every text file of the project for positions written as HAND/HAND, play each distinct
one, and add every cycle found (reachable or not) to the cycle bank inbox (source = file). CPU, resumable.

Per file the result is cached in gpu_bmn/plan/cycle_bank_cache/scan_<hash>.json (files already scanned and not
changed are skipped). ALL_INFINITE_DECKS_MASTER.txt and the bank's own files are skipped (already in the bank).
Usage (project root): python -u gpu_bmn/plan/fetch_lost_cycles.py [THREADS]   then rebuild: cycle_bank.py
"""
import hashlib, json, multiprocessing, os, re, sys, time
sys.path.insert(0, os.path.abspath("gpu_bmn")); sys.path.insert(0, os.path.abspath("gpu_bmn/plan"))
from cycle_bank import keyinfo, add, CACHE

PAT = re.compile(r"(?<![-JQKA])([-JQKA]{1,60})/([-JQKA]{1,60})(?![-JQKA])")
SKIP = ("ALL_INFINITE_DECKS_MASTER.txt", "cycle_bank", ".git", "node_modules")


def scan(path):
    st = os.stat(path)
    h = hashlib.md5(f"{path}|{st.st_size}|{st.st_mtime}".encode()).hexdigest()[:16]
    cf = f"{CACHE}/scan_{h}.json"
    if os.path.exists(cf):
        return path, json.load(open(cf)), True
    pos = set()
    try:
        with open(path, errors="ignore") as f:
            for line in f:
                for m in PAT.finditer(line):
                    x, y = m.group(1), m.group(2)
                    if any(c != "-" for c in x + y) and 4 <= len(x) + len(y) <= 60:
                        pos.add((x, y))
    except OSError:
        pass
    found = {}
    for x, y in pos:
        r = keyinfo(x, y)
        if r:
            pack = "".join(sorted(c for c in x + y if c != "-"))
            found.setdefault(pack + " " + r[0], r[1:])
    res = dict(positions=len(pos), cycles=found)
    json.dump(res, open(cf + ".part", "w")); os.replace(cf + ".part", cf)
    return path, res, False


def main():
    threads = int(sys.argv[1]) if len(sys.argv) > 1 else 12
    os.makedirs(CACHE, exist_ok=True)
    files = []
    for root, dirs, fs in os.walk("."):
        if any(s in root for s in SKIP):
            continue
        for f in fs:
            if f.endswith((".txt", ".log", ".jsonl", ".json", ".md", ".tex", ".csv")) and not any(s in f for s in SKIP):
                files.append(os.path.join(root, f))
    files.sort(key=lambda p: os.path.getsize(p))
    print(f"{len(files)} files to scan", flush=True)
    t0 = time.time(); allc = {}
    with multiprocessing.Pool(threads) as pool:
        for i, (path, res, cached) in enumerate(pool.imap_unordered(scan, files), 1):
            for pk in res["cycles"]:
                allc.setdefault(pk, path)
            if res["cycles"] and not cached:
                print(f"  {path}: {res['positions']:,} positions, {len(res['cycles'])} cycles", flush=True)
            if i % 200 == 0:
                print(f"[{i}/{len(files)}] {len(allc):,} distinct cycles so far ({time.time() - t0:.0f} s)", flush=True)
    for pk, path in allc.items():
        pack, key = pk.split(" ")
        add(pack, key, "scan:" + path.replace("\\", "/").lstrip("./"))
    print(f"DONE: {len(allc):,} distinct cycles found in files, added to the bank inbox ({time.time() - t0:.0f} s)", flush=True)


if __name__ == "__main__":
    main()

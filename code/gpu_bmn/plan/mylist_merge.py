"""Merges long random games into my_list.txt (top 100k, lines "turns tricks deck"), 2026-11-10: after each round of random
deals, the list is updated. Duplicate decks are kept once; order by turns, then tricks, both falling; the file is replaced in one step.
Usage, from the project root: mylist_merge.py NEW_FILE..."""
import os, sys, time

LIST, KEEP = "my_list.txt", 100000


def read(f):
    for l in open(f):
        w = l.split()
        if len(w) >= 3 and w[0].isdigit() and w[1].isdigit():
            yield int(w[0]), int(w[1]), w[2]


def main():
    # The GPU and CPU rounds both merge here: one merge at a time (lock file, removed when done; a lock older than 10 min is stale).
    # The lock lives in TEMP, outside the synced folder: a sync client may hold new files open, so removing a lock next to my_list.txt can fail.
    lock = os.path.join(os.environ.get("TEMP", "."), "bmn_my_list.lock")
    while True:
        try:
            os.close(os.open(lock, os.O_CREAT | os.O_EXCL))
            break
        except FileExistsError:
            try:
                if time.time() - os.path.getmtime(lock) > 600:
                    os.remove(lock)
            except OSError:
                pass
            time.sleep(1)
    try:
        merge()
    finally:
        for _ in range(30):
            try:
                os.remove(lock)
                break
            except OSError:
                time.sleep(1)


def merge():
    best = {}
    for t, k, d in read(LIST):
        best[d] = max(best.get(d, (0, 0)), (t, k))
    old = set(best)
    cut_before = min(best.values())[0] if best else 0
    seen = 0
    for f in sys.argv[1:]:
        for t, k, d in read(f):
            seen += 1
            if (t, k) > best.get(d, (0, 0)):
                best[d] = (t, k)
    rows = sorted(((t, k, d) for d, (t, k) in best.items()), key=lambda r: (-r[0], -r[1], r[2]))[:KEEP]
    added = sum(1 for _, _, d in rows if d not in old)
    tmp = LIST + ".tmp"
    with open(tmp, "w", newline="\n") as f:
        f.write("".join(f"{t} {k} {d}\n" for t, k, d in rows))
    os.replace(tmp, LIST)
    print(f"read {seen:,} games; {added:,} new in the top {KEEP:,}; cutoff {cut_before} -> {rows[-1][0]} turns; "
          f"longest {rows[0][0]} turns {rows[0][1]} tricks", flush=True)


if __name__ == "__main__":
    main()

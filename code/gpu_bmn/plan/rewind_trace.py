"""Rewinds the new cycles from trace_equations.py to equal deals, largest size first: every cycle at 46-52 cards with 4 courts and at
3 courts, 60 s per cycle. Live log every 20 s, a memory limit, and a restart skips cycles already done. Equal deals are verified by
replay and compared with the master file. Run from the project root: rewind_trace.py IN DEALS DONE [MIN_SIZE]"""
import collections, ctypes, os, sys, time
sys.path.insert(0, "gpu_bmn"); sys.path.insert(0, "gpu_bmn/plan")
import process_skeleton as ps
from trace_equations import rss_mb

MAX_MB = 6000
inp, deals_path, done_path = sys.argv[1:4]; MIN_SIZE = int(sys.argv[4]) if len(sys.argv) > 4 else 46
todo = []
for l in open(inp):
    w = l.split()
    if len(w) != 7: continue
    c, n = int(w[0]), int(w[1])
    if (c == 4 and n >= MIN_SIZE) or (c == 3 and n >= 38): todo.append((n, c, int(w[3]), w[4], int(w[5]), w[6]))
todo.sort(key=lambda t: (-t[0], -t[2]))
wanted = {(t[1], t[0]) for t in todo}
master = set()
for l in open("ALL_INFINITE_DECKS_MASTER.txt", errors="replace"):
    p = l.split()
    if len(p) >= 4 and p[0] != "#" and (int(p[0]), int(p[1])) in wanted: master.add(p[3])
done = set(open(done_path).read().split()) if os.path.exists(done_path) else set()
print(time.strftime("%H:%M:%S"), f"{len(todo)} cycles, {len(done)} already done, master decks at these sizes {len(master)}", flush=True)
stats = collections.Counter(); per = collections.defaultdict(collections.Counter); t0 = last = time.time()
fd = open(deals_path, "a"); fdone = open(done_path, "a")
for i, (n, c, near, deck, mover, q) in enumerate(todo):
    if q in done: continue
    a, b = deck.split("/"); st = ps.loop_of((a, b, mover))
    half = n // 2; got, complete = ps.rewind(st, half, 60)
    good = [d[:half] + "/" + d[half:] for d in got if ps.loop_of((d[:half], d[half:], 0))]
    fresh = [d for d in good if d not in master]
    k = (c, n); per[k]["cycles"] += 1; per[k]["with deals"] += bool(good); per[k]["deals"] += len(good); per[k]["new deals"] += len(fresh); per[k]["cut"] += not complete
    stats["done"] += 1; stats["deals"] += len(good); stats["new"] += len(fresh)
    for d in fresh: fd.write(f"{c} {n} {len(st)} {near} {d}\n")
    fd.flush(); fdone.write(q + "\n"); fdone.flush()
    now = time.time()
    if now - last >= 20:
        last = now
        print(time.strftime("%H:%M:%S"), f"cycle {i + 1} of {len(todo)}, size {n}, {now - t0:.0f} s, equal deals {stats['deals']}, new deals {stats['new']}, memory {rss_mb():.0f} MB", flush=True)
        if rss_mb() > MAX_MB:
            print("STOPPED: memory limit; restart to continue", flush=True); break
else:
    print("FINISHED", flush=True)
for k in sorted(per, reverse=True): print(k, dict(per[k]), flush=True)

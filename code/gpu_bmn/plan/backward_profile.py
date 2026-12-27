"""Why are some cycles unreachable? Backward profile of bank cycles (2026-11-17). CPU, one process, resumable.

Rewinds each cycle of PACK at size N with predecessors() (process_skeleton) breadth-first, up to CAP states, and records:
  states, depth (rewind steps), complete (no more predecessors), deals (states with equal hands),
  best balance = smallest |len(A)-len(B)| reached and the depth where first reached,
  largest small hand reached, and dead ends (states with no predecessor) split by the reason:
    court_tail  - the last winner's hand ends with a court card (a won pile always ends with a blank)
    no_pile     - it ends with a blank, but no tail of it replays as a legal won pile
Output: gpu_bmn/plan/backward_profile/<PACK>_<N>.txt, one line per cycle (finished cycles are skipped on restart),
then a summary split by the bank's reach flag.
Usage (project root): python -u gpu_bmn/plan/backward_profile.py PACK N [CAP]
"""
import collections, json, os, sys, time
sys.path.insert(0, os.path.abspath("gpu_bmn"))
import process_skeleton as ps

D = "gpu_bmn/plan/backward_profile"


def profile(key, cap):
    a, b = key.split("/"); half = (len(a) + len(b)) // 2
    st = ps.loop_of((a, b, 0))
    seen = set(st); frontier = set(st); depth = 0
    best = min(abs(len(x) - len(y)) for x, y, _ in st); best_d = 0
    big_small = max(min(len(x), len(y)) for x, y, _ in st)
    dead = collections.Counter()
    deals = sum(len(x) == half for x, y, _ in st)   # 2026-11-30: equal deals ON the cycle count too (were missed: 236 vs 238 at 3 courts 44)
    while frontier and len(seen) < cap:
        nxt = set()
        for s in frontier:
            pr = ps.predecessors(s)
            if not pr and s not in st:
                w = (s[0], s[1])[s[2]]
                dead["court_tail" if (not w or w[-1] != "-") else "no_pile"] += 1
            for x in pr:
                if x not in seen:
                    seen.add(x); nxt.add(x)
        if not nxt:
            break
        depth += 1
        for x, y, _ in nxt:
            d = abs(len(x) - len(y))
            if d < best:
                best, best_d = d, depth
            big_small = max(big_small, min(len(x), len(y)))
            deals += len(x) == half
        frontier = nxt
    return dict(key=key, tricks=len(st), states=len(seen), depth=depth, complete=len(seen) < cap, deals=deals,
                best_balance=best, best_depth=best_d, biggest_small=big_small, half=half,
                dead_court_tail=dead["court_tail"], dead_no_pile=dead["no_pile"])


def main():
    pack, n = sys.argv[1], int(sys.argv[2]); cap = int(sys.argv[3]) if len(sys.argv) > 3 else 1000000
    os.makedirs(D, exist_ok=True); out = f"{D}/{pack}_{n}.txt"
    cyc = {}
    for f in ("gpu_bmn/plan/cycle_bank.jsonl", "gpu_bmn/plan/cycle_bank_inbox.jsonl"):
        for l in open(f):
            if f'"{pack}"' in l:
                e = json.loads(l)
                k = e["key"]
                if len(k) - 1 == n:
                    cyc[k] = e.get("reach") if e.get("reach") is not None else cyc.get(k, "?")
    done = {}
    if os.path.exists(out):
        for l in open(out):
            if l.startswith("{"):
                r = json.loads(l); done[r["key"]] = r
    print(f"{pack} {n}: {len(cyc)} cycles in the bank, {len(done)} already profiled, cap {cap:,} states", flush=True)
    with open(out, "a") as f:
        for k in sorted(cyc):
            if k in done:
                continue
            t = time.time(); r = profile(k, cap); r["reach"] = cyc[k]; r["seconds"] = round(time.time() - t, 1)
            f.write(json.dumps(r) + "\n"); f.flush(); done[k] = r
            print(f"  {k} reach={r['reach']} tricks {r['tricks']} states {r['states']:,} depth {r['depth']} "
                  f"best balance {r['best_balance']} (half {r['half']}) deals {r['deals']} {r['seconds']} s", flush=True)
    by = collections.defaultdict(list)
    for r in done.values():
        by[r["reach"]].append(r)
    with open(out, "a") as f:
        for reach, rs in sorted(by.items(), key=lambda x: str(x[0])):
            s = (f"# {time.strftime('%Y-%m-%d %H:%M')} reach={reach}: {len(rs)} cycles; states median "
                 f"{sorted(r['states'] for r in rs)[len(rs) // 2]:,}, max {max(r['states'] for r in rs):,}; depth max "
                 f"{max(r['depth'] for r in rs)}; best balance {collections.Counter(r['best_balance'] for r in rs).most_common()}; "
                 f"capped {sum(not r['complete'] for r in rs)}; dead ends court_tail {sum(r['dead_court_tail'] for r in rs):,}, "
                 f"no_pile {sum(r['dead_no_pile'] for r in rs):,}")
            print(s, flush=True); f.write(s + "\n")


if __name__ == "__main__":
    main()

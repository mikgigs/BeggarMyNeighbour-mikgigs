"""Bridge the 3-court gaps (42 and 50 cards) from the ends of the growth families. CPU, resumable.

1. Family members: breadth-first walks (single blank inserted/removed along cycles, family_windows.walk) from every
   known full-3-court cycle at 38-52 (master + brute-force cycles); all members at the source sizes are kept.
2. Moves into the gap sizes, from every member's smallest position:
     40 -> 42 and 48 -> 50: insert two blanks anywhere;   44 -> 42 and 52 -> 50: remove two blanks;
     41 -> 42: insert one blank and move one court anywhere;   51 -> 50: remove one blank and move one court.
   A move that gives a position on a cycle at 42 or 50 is a FIRST cycle at that size: it is recorded, added to the
   cycle bank, and rewound to equal deals.
Output: gpu_bmn/plan/bridge/members.json (step 1), bridge/results.jsonl (one line per source cycle; done ones
skipped), bridge/found.txt. Usage (project root): python -u gpu_bmn/plan/bridge_gaps.py [THREADS] [CAP]
"""
import json, multiprocessing, os, sys, time
sys.path.insert(0, os.path.abspath("gpu_bmn")); sys.path.insert(0, os.path.abspath("gpu_bmn/plan"))
import process_skeleton as ps
from family_windows import walk, cycle_from
from cycle_bank import add

D = "gpu_bmn/plan/bridge"; PACK = "AAAJJJKKKQQQ"
SRC = {40: ("ins2", 42), 48: ("ins2", 50), 44: ("del2", 42), 52: ("del2", 50), 41: ("ins1move", 42), 51: ("del1move", 50)}


def key_of(st):
    k = min(st)
    return k[0] + "/" + k[1]


def ins1(pos):
    a, b = pos
    out = {(a[:i] + "-" + a[i:], b) for i in range(len(a) + 1)}
    out |= {(a, b[:i] + "-" + b[i:]) for i in range(len(b) + 1)}
    return out


def del1(pos):
    a, b = pos; out = set()
    for i, c in enumerate(a):
        if c == "-" and len(a) > 1:
            out.add((a[:i] + a[i + 1:], b))
    for i, c in enumerate(b):
        if c == "-" and len(b) > 1:
            out.add((a, b[:i] + b[i + 1:]))
    return out


def move1(pos):
    """Move one court to any other place, in either hand."""
    a, b = pos; out = set()
    for side, h in ((0, a), (1, b)):
        for i, c in enumerate(h):
            if c == "-":
                continue
            rest = h[:i] + h[i + 1:]
            if not rest and len((a, b)[1 - side]) == 0:
                continue
            ra, rb = (rest, b) if side == 0 else (a, rest)
            for j in range(len(ra) + 1):
                out.add((ra[:j] + c + ra[j:], rb))
            for j in range(len(rb) + 1):
                out.add((ra, rb[:j] + c + rb[j:]))
    return {p for p in out if p[0] and p[1]}


def moves(key, kind):
    pos = tuple(key.split("/"))
    if kind == "ins2":
        return {y for x in ins1(pos) for y in ins1(x)}
    if kind == "del2":
        return {y for x in del1(pos) for y in del1(x)}
    if kind == "ins1move":
        return {y for x in move1(pos) for y in ins1(x)}
    if kind == "del1move":
        return {y for x in move1(pos) for y in del1(x)}
    return set()


def job(args):
    key, kind = args
    found = {}
    for pos in moves(key, kind):
        if not pos[0] or not pos[1]:
            continue
        st = cycle_from(pos)
        if st:
            found[key_of(st)] = len(st)
    return key, kind, found


def main():
    threads = int(sys.argv[1]) if len(sys.argv) > 1 else 12; cap = int(sys.argv[2]) if len(sys.argv) > 2 else 3000
    os.makedirs(D, exist_ok=True); t0 = time.time()
    mf = f"{D}/members.json"
    if os.path.exists(mf):
        members = {int(k): v for k, v in json.load(open(mf)).items()}
    else:
        seeds = set()
        for l in open("ALL_INFINITE_DECKS_MASTER.txt"):
            w = l.split()
            if len(w) > 3 and w[0] == "3" and 38 <= int(w[1]) <= 52:
                x, y = w[3].split("/"); st = ps.loop_of((x, y, 0))
                if st:
                    seeds.add(min(((p, q) if r == 0 else (q, p)) for p, q, r in st))
        for l in open("gpu_bmn/plan/brute/analysis_cycles.txt"):
            w = l.split()
            if w and w[0].startswith("JQKA3_"):
                x, y = w[w.index("cycle") + 1].split("/"); st = ps.loop_of((x, y, 0))
                seeds.add(min(((p, q) if r == 0 else (q, p)) for p, q, r in st))
        print(f"{len(seeds)} seed cycles at 38-52; walking their families (cap {cap})", flush=True)
        members = {n: set() for n in SRC}
        with multiprocessing.Pool(threads) as pool:
            for key, sizes, mem, capped in pool.imap_unordered(walk, [(s, cap) for s in seeds]):
                for m in mem:
                    a, b = m.split("/"); n = len(a) + len(b)
                    if n in members:
                        members[n].add(m)
                    add(PACK, m, "bridge_family_walk", reach="odd" if n % 2 else None)
        members = {n: sorted(v) for n, v in members.items()}
        json.dump(members, open(mf, "w"))
    print("family members at the source sizes:", {n: len(v) for n, v in members.items()}, f"({time.time() - t0:.0f} s)", flush=True)
    rf = f"{D}/results.jsonl"
    done = {json.loads(l)["cycle"] for l in open(rf)} if os.path.exists(rf) else set()
    todo = [(k, SRC[n][0]) for n, v in sorted(members.items()) for k in v if k not in done]
    print(f"{len(todo)} source cycles to try", flush=True)
    hits = 0
    with multiprocessing.Pool(threads) as pool, open(rf, "a") as fo, open(f"{D}/found.txt", "a") as ff:
        for i, (key, kind, found) in enumerate(pool.imap_unordered(job, todo), 1):
            fo.write(json.dumps(dict(cycle=key, move=kind, found=found)) + "\n"); fo.flush()
            for k, T in found.items():
                hits += 1
                a, b = k.split("/"); n = len(a) + len(b)
                st = ps.loop_of((a, b, 0))
                deals, complete = ps.rewind(st, n // 2, 60)
                good = [d[:n // 2] + "/" + d[n // 2:] for d in deals if ps.loop_of((d[:n // 2], d[n // 2:], 0))]
                ff.write(f"{n} {T} {k} from {key} by {kind}: {len(good)} equal deals (rewind {'complete' if complete else 'NOT complete'}) {' '.join(good[:20])}\n"); ff.flush()
                add(PACK, k, "bridge_gaps", reach="yes" if good else ("no" if complete else None))
                print(f"*** CYCLE AT {n} CARDS: {k} ({T} tricks) from {key} by {kind}; {len(good)} equal deals", flush=True)
            if i % 50 == 0 or i == len(todo):
                print(f"[{i}/{len(todo)}] cycles at 42/50 found so far {hits} ({time.time() - t0:.0f} s)", flush=True)
    print(f"DONE: {hits} cycles at 42/50", flush=True)


if __name__ == "__main__":
    main()

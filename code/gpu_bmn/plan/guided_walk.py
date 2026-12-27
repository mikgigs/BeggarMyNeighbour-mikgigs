"""Guided walk from near-miss cycles toward equal deals (2026-11-09). A cycle's score is the best balance of its backward tree (26 at
52 cards means an equal deal). From the 52-card cycles of trace_new_cycles.txt with the highest scores, small edits of one position (swap
two cards, or move one card to the other hand) are tried; edits that are still cycles and do not lower the score go into a best-first
queue. Any cycle with score 26 is rewound, and equal deals are checked against the master file.
One thread, live log every 20 s, memory limit, checkpoint every 60 s. Run from the project root: guided_walk.py OUT CHECKPOINT SECONDS"""
import collections, hashlib, heapq, os, pickle, random, sys, time
sys.path.insert(0, "gpu_bmn"); sys.path.insert(0, "gpu_bmn/plan")
import process_skeleton as ps
from cycle_surgery import key
from trace_equations import rss_mb
from reach_features import features

N, HALF, MAX_MB, SAMPLE = 52, 26, 4000, 1500


def fp(k): return int.from_bytes(hashlib.md5(repr(k).encode()).digest()[:8], "big")


def neighbours(a, b):
    """random single edits: swap two cards anywhere, or move one card to any place in the other hand"""
    A, B = list(a), list(b); out = set(); na, nb = len(A), len(B)
    for _ in range(SAMPLE):
        r = random.random()
        if r < 0.6:
            i, j = random.randrange(na + nb), random.randrange(na + nb)
            c = A + B
            if c[i] == c[j]: continue
            c[i], c[j] = c[j], c[i]; out.add(("".join(c[:na]), "".join(c[na:])))
        elif r < 0.8 and na > 2:
            i = random.randrange(na); j = random.randrange(nb + 1); x = A[:i] + A[i + 1:]; y = B[:j] + [A[i]] + B[j:]
            out.add(("".join(x), "".join(y)))
        elif nb > 2:
            i = random.randrange(nb); j = random.randrange(na + 1); y = B[:i] + B[i + 1:]; x = A[:j] + [B[i]] + A[j:]
            out.add(("".join(x), "".join(y)))
    return out


def main():
    out_path, ckpt, seconds = sys.argv[1], sys.argv[2], float(sys.argv[3])
    random.seed(20261109)
    master = set()
    for l in open("ALL_INFINITE_DECKS_MASTER.txt", errors="replace"):
        p = l.split()
        if len(p) >= 4 and p[0] == "4" and p[1] == "52": master.add(p[3])
    if os.path.exists(ckpt):
        with open(ckpt, "rb") as f: S = pickle.load(f)
        print("resuming: cycles seen", len(S["seen"]), flush=True)
    else:
        S = {"seen": set(), "heap": [], "n": 0, "stats": collections.Counter(), "best": 0, "dist": collections.Counter()}
        for l in open("gpu_bmn/plan/trace_new_cycles.txt"):
            w = l.split()
            if len(w) == 7 and w[0] == "4" and w[1] == "52":
                x, y = w[4].split("/"); st = ps.loop_of((x, y, int(w[5])))
                if not st: continue
                k = fp(key(st))
                if k in S["seen"]: continue
                f = features(st, N); S["seen"].add(k); S["n"] += 1; S["dist"][f["best balance in tree"]] += 1
                heapq.heappush(S["heap"], (-f["best balance in tree"], -f["closest"], S["n"], st))
        print("start cycles", len(S["heap"]), "by score", sorted(S["dist"].items()), flush=True)
    t0 = last = last_save = time.time(); fo = open(out_path, "a"); stats = S["stats"]; stopped = False
    while S["heap"] and time.time() - t0 < seconds:
        sc, cl, _, st = heapq.heappop(S["heap"]); stats["expanded"] += 1; score0 = -sc
        base = max(st, key=lambda s: min(len(s[0]), len(s[1])))
        m0 = base[2]
        for a, b in neighbours(base[0], base[1]):
            stats["edits"] += 1
            s2 = ps.loop_of((a, b, m0))
            if not s2: continue
            stats["still cycles"] += 1
            k = fp(key(s2))
            if k in S["seen"]: continue
            S["seen"].add(k); f = features(s2, N); stats["new cycles"] += 1; v = f["best balance in tree"]
            S["dist"][v] += 1; S["best"] = max(S["best"], v)
            if f["label"]:
                stats["reachable"] += 1; got, _ = ps.rewind(s2, HALF, 20)
                good = [z[:HALF] + "/" + z[HALF:] for z in got if ps.loop_of((z[:HALF], z[HALF:], 0))]
                fresh = [z for z in good if z not in master]
                stats["equal deals"] += len(good); stats["NEW deals"] += len(fresh)
                for z in fresh: fo.write(f"{len(s2)} {f['closest']} {z}\n")
                fo.flush()
            if v >= score0 - 1 and len(S["heap"]) < 200000:
                S["n"] += 1; heapq.heappush(S["heap"], (-v, -f["closest"], S["n"], s2))
            now = time.time()
            if now - last >= 20:
                last = now; mem = rss_mb()
                print(time.strftime("%H:%M:%S"), f"{now - t0:.0f} s, expanded {stats['expanded']}, edits {stats['edits']}, still cycles {stats['still cycles']}, new cycles {stats['new cycles']}, queue {len(S['heap'])}, best score {S['best']}, reachable {stats['reachable']}, equal deals {stats['equal deals']}, NEW deals {stats['NEW deals']}, memory {mem:.0f} MB", flush=True)
                if mem > MAX_MB:
                    print("STOPPED: memory limit; restart to continue", flush=True); stopped = True; break
            if now - last_save >= 60:
                with open(ckpt + ".tmp", "wb") as f2: pickle.dump(S, f2)
                os.replace(ckpt + ".tmp", ckpt); last_save = now
            if now - t0 >= seconds: break
        if stopped: break
    with open(ckpt + ".tmp", "wb") as f2: pickle.dump(S, f2)
    os.replace(ckpt + ".tmp", ckpt)
    print("score distribution of all cycles seen:", sorted(S["dist"].items()), flush=True)
    print("STOPPED" if stopped else "FINISHED", dict(stats), flush=True)


if __name__ == "__main__":
    main()

"""Family windows from the absorption lemma (CPU, minutes).

For every bank cycle of a pack: capacity of each court Y (absorption_test.capacities: min(r-1) over the plays of the
physical Y in one labelled period). Insertions at different courts do not interact (each is absorbed by its own
payment), so the cycle can grow by pure insertion up to   ceiling = n + sum over courts of max(cap, 0).
Check: insert cap(Y) blanks before every court at once and confirm the result is a cycle of size = ceiling.
Per size: cycles, how many are family tops (all caps 0), max ceiling, and the sizes the ceilings reach.
Resumable: one line per finished cycle in OUT.part (key + result), re-read on restart.
Usage (project root): python -u gpu_bmn/plan/family_ceiling.py PACK [THREADS]
Output gpu_bmn/plan/family_ceiling_<PACK>.txt
"""
import collections, json, multiprocessing, os, sys
sys.path.insert(0, os.path.abspath("gpu_bmn")); sys.path.insert(0, os.path.abspath("gpu_bmn/plan"))
from absorption_test import capacities
from family_windows import cycle_from


def job(key):
    a, b = key.split("/")
    cap = capacities(a, b)
    if cap is None:
        return key, None
    hands = [list(a), list(b)]; off = [0, len(a)]
    caps = []; grown = []
    for s in (0, 1):
        h = []
        for j, c in enumerate(hands[s]):
            if c != "-":
                k = max(cap[off[s] + j], 0); caps.append((c, cap[off[s] + j])); h.append("-" * k)
            h.append(c)
        grown.append("".join(h))
    n = len(a) + len(b); ceil = n + sum(max(c, 0) for _, c in caps)
    ok = cycle_from((grown[0], grown[1])) is not None
    return key, {"n": n, "ceil": ceil, "ok": ok, "caps": "".join(f"{c}{v if v >= 0 else 'x'}" for c, v in caps)}


def main():
    pack = sys.argv[1]; threads = int(sys.argv[2]) if len(sys.argv) > 2 else 11
    out = f"gpu_bmn/plan/family_ceiling_{pack}.txt"; part = out + ".part"
    keys = [json.loads(l)["key"] for l in open("gpu_bmn/plan/cycle_bank.jsonl") if f'"pack": "{pack}"' in l]
    done = {}
    if os.path.exists(part):
        for l in open(part):
            k, r = l.rstrip("\n").split("\t"); done[k] = json.loads(r)
    todo = [k for k in keys if k not in done]
    print(f"{pack}: {len(keys)} cycles, {len(done)} done, {len(todo)} to do", flush=True)
    with open(part, "a") as f, multiprocessing.Pool(threads) as pool:
        for i, (k, r) in enumerate(pool.imap_unordered(job, todo, chunksize=4), 1):
            done[k] = r; f.write(f"{k}\t{json.dumps(r)}\n"); f.flush()
            if i % 500 == 0:
                print(f"  {i}/{len(todo)}", flush=True)
    by = collections.defaultdict(list)
    for k, r in done.items():
        if r:
            by[r["n"]].append(r)
    o = open(out, "w"); say = lambda s: (print(s, flush=True), o.write(s + "\n"))
    say(f"{pack}: ceiling = n + sum of court capacities (absorption lemma); check = max insertion is a cycle")
    say(f"{'n':>3} {'cycles':>7} {'tops (all caps 0)':>17} {'max ceiling':>11} {'check failed':>12}  ceilings reached")
    for n in sorted(by):
        rs = by[n]; cs = collections.Counter(r["ceil"] for r in rs)
        say(f"{n:>3} {len(rs):>7} {sum(r['ceil'] == n for r in rs):>17} {max(cs):>11} {sum(not r['ok'] for r in rs):>12}  "
            + " ".join(f"{c}:{v}" for c, v in sorted(cs.items())))
    skipped = sum(1 for r in done.values() if r is None)
    say(f"skipped (no labelled repeat within the limit): {skipped}")


if __name__ == "__main__":
    main()

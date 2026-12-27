"""Why does the backward history of an unreachable cycle stop short of equal hands? (2026-11-17) CPU, one process.

For each cycle of PACK at size N in the bank: full backward tree (process_skeleton.predecessors). Take the states with
the best balance (closest to equal hands) and ask why none of them leads one trick further back to a better one:
  winner_small - the hand that won the last trick is the SMALLER hand (undoing its trick makes the gap bigger)
  court_tail   - the winner is the bigger hand, but its hand ends with a court card: it cannot have just won a pile
  no_pile      - ends with a blank, but no tail of it replays as a legal trick
  worse_only   - predecessors exist, but each one is as unbalanced or worse
The same statistics are taken for reachable cycles at the balance 2 cards above equal (the last step before a deal).
Output: gpu_bmn/plan/backward_profile/near_miss_<PACK>_<N>.txt
Usage (project root): python -u gpu_bmn/plan/near_miss.py PACK N
"""
import collections, json, os, sys
sys.path.insert(0, os.path.abspath("gpu_bmn"))
import process_skeleton as ps


def why(s):
    a, b, p = s
    w, l = (a, b)[p], (a, b)[1 - p]
    gap = abs(len(a) - len(b))
    if len(w) < len(l):
        return "winner_small"
    if not w or w[-1] != "-":
        return "court_tail"
    pr = ps.predecessors(s)
    if not pr:
        return "no_pile"
    if all(abs(len(x) - len(y)) >= gap for x, y, _ in pr):
        return "worse_only"
    return "improves"


def tree(key):
    a, b = key.split("/")
    st = ps.loop_of((a, b, 0)); seen = set(st); fr = set(st)
    while fr:
        nx = set()
        for s in fr:
            for x in ps.predecessors(s):
                if x not in seen:
                    seen.add(x); nx.add(x)
        fr = nx
    return seen


def main():
    pack, n = sys.argv[1], int(sys.argv[2])
    rows = [json.loads(l) for l in open(f"gpu_bmn/plan/backward_profile/{pack}_{n}.txt") if l.startswith("{")]
    out = open(f"gpu_bmn/plan/backward_profile/near_miss_{pack}_{n}.txt", "w")
    say = lambda s: (print(s, flush=True), out.write(s + "\n"))
    for kind in ("no", "yes"):
        rs = [r for r in rows if (r["reach"] == "yes") == (kind == "yes")]
        if not rs:
            continue
        reasons = collections.Counter(); examples = collections.defaultdict(list); nstates = 0
        for r in rs:
            t = tree(r["key"])
            target = r["best_balance"] if kind == "no" else 2
            for s in t:
                if abs(len(s[0]) - len(s[1])) == target:
                    w = why(s); reasons[w] += 1; nstates += 1
                    if len(examples[w]) < 3:
                        examples[w].append(f"{s[0]}/{s[1]} winner={'AB'[s[2]]}")
        say(f"{pack} {n} reach={kind}: {len(rs)} cycles, {nstates} states at {'best' if kind == 'no' else '2-off'} balance")
        for w, c in reasons.most_common():
            say(f"  {w:13s} {c:6d} ({100 * c / nstates:.0f}%)   e.g. {examples[w][0]}")


if __name__ == "__main__":
    main()

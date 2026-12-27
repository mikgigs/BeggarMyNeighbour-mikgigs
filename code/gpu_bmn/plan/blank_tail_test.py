"""Tests: a cycle is reachable when a hand has a long blank run right before its final court and penalty. For each cycle position the
leader's hand is read as ... run X blanks(pen X); undoing that trick returns about run/2 + pen cards to the other hand. The score of a
cycle is the best (smaller hand + run/2 + pen) over its positions where the leader holds the larger hand. Compared with the true label
from the backward tree. One thread, live log. Run from the project root."""
import collections, statistics, sys, time
sys.path.insert(0, "gpu_bmn"); sys.path.insert(0, "gpu_bmn/plan")
import process_skeleton as ps
from cycle_surgery import key
from reach_features import features, auc, PER_SIZE

PEN = {"J": 1, "Q": 2, "K": 3, "A": 4}


def tail(hand):
    """(pen, blank run before the last court) if the hand ends in a court followed by exactly its penalty in blanks, else None"""
    i = len(hand) - 1
    while i >= 0 and hand[i] == "-": i -= 1
    if i < 0 or hand[i] not in PEN or len(hand) - 1 - i != PEN[hand[i]]: return None
    j = i - 1
    while j >= 0 and hand[j] == "-": j -= 1
    return PEN[hand[i]], i - 1 - j


def score(st):
    best = bestrun = 0
    for a, b, m in st:
        lead, other = (a, b) if m == 0 else (b, a)
        if len(lead) <= len(other): continue
        t = tail(lead)
        if t:
            pen, run = t; bestrun = max(bestrun, run); best = max(best, len(other) + run // 2 + pen)
    return best, bestrun


items = []; seen = collections.Counter()
for l in open("gpu_bmn/plan/trace_new_cycles.txt"):
    w = l.split()
    if len(w) == 7 and w[0] == "4" and w[1] in ("38", "52") and seen[w[1]] < PER_SIZE:
        seen[w[1]] += 1; items.append((int(w[1]), w[4], int(w[5]), "equations"))
rows = collections.defaultdict(list); t0 = last = time.time()
for i, (n, deck, m, src) in enumerate(items):
    a, b = deck.split("/"); st = ps.loop_of((a, b, m))
    if not st: continue
    f = features(st, n); s, r = score(st)
    rows[n, src].append((f["label"], s, r, f["closest"]))
    if time.time() - last >= 20:
        last = time.time(); print(time.strftime("%H:%M:%S"), f"{i + 1} of {len(items)}", flush=True)
known = {}
for l in open("ALL_INFINITE_DECKS_MASTER.txt", errors="replace"):
    p = l.split()
    if len(p) >= 4 and p[0] == "4" and p[1] == "52":
        x, y = p[3].split("/"); st = ps.loop_of((x, y, 0))
        if st: known.setdefault(key(st), st)
for st in known.values():
    f = features(st, 52); s, r = score(st); rows[52, "known"].append((f["label"], s, r, f["closest"]))
for (n, src), v in sorted(rows.items()):
    pos = [x for x in v if x[0]]; neg = [x for x in v if not x[0]]; half = n // 2
    print(f"\nsize {n}, {src}: reachable {len(pos)}, unreachable {len(neg)}", flush=True)
    if pos: print("  reachable: score", sorted(collections.Counter(x[1] for x in pos).items()), "longest run", sorted(collections.Counter(x[2] for x in pos).items()))
    if neg: print("  unreachable: score", sorted(collections.Counter(x[1] for x in neg).items())[-12:], "longest run", sorted(collections.Counter(x[2] for x in neg).items())[-12:])
    if pos and neg:
        print(f"  AUC score {auc([float(x[1]) for x in pos], [float(x[1]) for x in neg]):.3f}, AUC longest run {auc([float(x[2]) for x in pos], [float(x[2]) for x in neg]):.3f}")
    hi = [x for x in v if x[1] >= half]
    print(f"  score >= n/2: {len(hi)} cycles, reachable among them {sum(x[0] for x in hi)}; reachable with score below n/2: {sum(1 for x in pos if x[1] < half)}", flush=True)
print("FINISHED", flush=True)

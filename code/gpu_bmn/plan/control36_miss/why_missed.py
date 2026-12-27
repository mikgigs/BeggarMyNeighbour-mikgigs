"""2026-11-19 (4 threads): why the 36-card J--J- control (junction_mh/control36) found only part of the known
reachable J--J- cycles. For each known cycle: closest hand (largest smaller hand, solver needs >= MIN_HAND 10), longest
5-card block word (list keeps <= 80 tricks), words missing from jwords5.txt, and whether J--J- occurs with the big hand
leading (the solver's start). Compares found vs missed. Output: control36_miss/report.txt, missed.txt."""
import collections, json, sys
sys.path.insert(0, "gpu_bmn"); sys.path.insert(0, "gpu_bmn/plan")
import process_skeleton as ps
from newfinds import info
D = "gpu_bmn/plan/control36_miss"
W = {tuple(l.split()[:2]) for l in open("gpu_bmn/plan/jwords_m/jwords5.txt") if l.split()}
found = {l.split()[0] for l in open("gpu_bmn/plan/junction_mh/control36/post_J--J-/post_cycles.txt")
         if l.split() and int(l.split()[2]) > 0}
rows = []
for g in ("gpu_bmn/plan/cycle_bank.jsonl", "gpu_bmn/plan/cycle_bank_inbox.jsonl"):
    for l in open(g):
        if '"AAAAJJJJKKKKQQQQ"' not in l or '"reach": "yes"' not in l:
            continue
        k = json.loads(l)["key"]
        if len(k) != 37:
            continue
        a, b = k.split("/"); st = ps.loop_of((a, b, 0))
        if not st:
            continue
        sm = [min(len(x), len(y)) for x, y, p in st]
        if min(sm) != 5 or not any("J--J-" in (x, y) for x, y, p in st):
            continue
        L = len(st); I = info(st); ch = [int(I[i][0] != I[i - 1][0]) for i in range(L)]
        cut = [i for i in range(L) if sm[i] == 5]
        longest = 0; miss = 0
        for m, s in enumerate(cut):
            e2 = cut[(m + 1) % len(cut)]
            idx = [(s + q) % L for q in range((e2 - s - 1) % L + 1)]
            longest = max(longest, len(idx))
            if ("".join(str(ch[i]) for i in idx), "".join(I[i][1] for i in idx)) not in W:
                miss += 1
        # leader at the J--J- states: p is the mover index (0: first hand)
        lead = set()
        for x, y, p in st:
            if x == "J--J-": lead.add("small" if p == 0 else "big")
            if y == "J--J-": lead.add("small" if p == 1 else "big")
        rows.append((k, k in found, max(sm), longest, miss, ",".join(sorted(lead)), L))
cnt = collections.Counter()
for k, f, cl, lg, ms, ld, L in rows:
    why = []
    if cl < 10: why.append("closest<10")
    if lg > 80: why.append("word>80")
    elif ms: why.append("word not in list")
    if "big" not in ld: why.append("J--J- only with small hand leading")
    cnt[("found" if f else "missed", " + ".join(why) or "none of these")] += 1
with open(f"{D}/missed.txt", "w", newline="\n") as fo:
    fo.write("# key found closest longest_word words_not_in_list leader tricks\n")
    for r in rows:
        fo.write(" ".join(map(str, r)) + "\n")
with open(f"{D}/report.txt", "w", newline="\n") as fo:
    fo.write(f"known reachable J--J- cycles at 36: {len(rows)}, found {sum(r[1] for r in rows)}\n")
    for (s, w), c in sorted(cnt.items()):
        fo.write(f"{s:7s} {c:6d}  {w}\n")
print(open(f"{D}/report.txt").read())

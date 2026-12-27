"""The three numbers we report for infinite games (2026-11-24: an unambiguous way to count infinites).
Per deck composition (courts c = 1..4 of each rank) and size n, equal hands only:
  cycles   reachable cycles in the cycle bank (export results/cycle_bank, reach 'yes'; full pack and the 1-3 court packs);
  layouts  distinct Jack-and-blank layouts of the infinite deals: Q, K, A written as H (the paper's class key), so a
           Jack-only class (all Q/K/A orders loop) counts ONCE; 'rank-blind' = layouts that are Jack-only classes;
  deals    infinite equal deals by the paper's rule (arxiv_draft/make_figures.py load_decks): master decks outside the
           Jack-only classes + classes x orders per class (34,650 for 4 courts). Exact, not a lower bound of listed lines.
'new' always means new to one of these numbers, never 'a new line in the master' (rank-blind members may be listed or not).
Reads ALL_INFINITE_DECKS_MASTER.txt, INFINITE_PATTERNS_JACK_ONLY.txt, the bank export. Writes gpu_bmn/plan/infinite_counts.md
(and .tsv). Read-only for all inputs. Usage (project root): python -u gpu_bmn/plan/count_infinites.py"""
import collections, glob, gzip, time

REPO = "./"
PACK = {1: "AJKQ", 2: "AAJJKKQQ", 3: "AAAJJJKKKQQQ", 4: "AAAAJJJJKKKKQQQQ"}
key = lambda flat: flat.replace("Q", "H").replace("K", "H").replace("A", "H")
t0 = time.time()
cls = collections.defaultdict(set); per = {}
for l in open("INFINITE_PATTERNS_JACK_ONLY.txt", encoding="utf-8"):
    if l.startswith("#") or not l.strip(): continue
    f = l.split(); k = (int(f[0]), int(f[1])); cls[k].add(f[3].replace("/", "")); per[k] = int(f[4])
lay = collections.defaultdict(set); outside = collections.Counter(); listed = collections.Counter()
for l in open("ALL_INFINITE_DECKS_MASTER.txt", encoding="utf-8", errors="replace"):
    if l.startswith("#"): continue
    f = l.split(" ", 5)
    if len(f) < 4 or not f[0].isdigit(): continue
    c, n = int(f[0]), int(f[1])
    if n > 52: continue
    x, _, y = f[3].partition("/")
    if len(x) != len(y): continue
    k = (c, n); listed[k] += 1; h = key(x + y)
    if h not in cls.get(k, ()): outside[k] += 1; lay[k].add(h)
print(f"master read, {time.time() - t0:.0f} s", flush=True)
cyc = collections.Counter(); inv = {v: c for c, v in PACK.items()}
for fn in glob.glob(f"{REPO}/results/cycle_bank/bank_*.txt.gz"):
    for l in gzip.open(fn, "rt"):
        w = l.split()
        if len(w) > 4 and w[4] == "yes" and w[1] in inv and w[2].isdigit(): cyc[(inv[w[1]], int(w[2]))] += 1
rows = []
for k in sorted(set(listed) | set(cls)):
    nb = len(cls.get(k, ())); deals = outside[k] + nb * per.get(k, 0)
    rows.append((k[0], k[1], cyc.get(k, 0), len(lay[k]) + nb, nb, deals, listed[k]))
with open("gpu_bmn/plan/infinite_counts.tsv", "w", newline="\n") as fo:
    fo.write("courts\tsize\treachable_cycles\tlayouts\trank_blind_layouts\tinfinite_deals\tlisted_in_master\n")
    for r in rows: fo.write("\t".join(map(str, r)) + "\n")
with open("gpu_bmn/plan/infinite_counts.md", "w", encoding="utf-8", newline="\n") as fo:
    fo.write(f"# Infinite equal deals: the three numbers ({time.strftime('%Y-%m-%d %H:%M')})\n\n"
             "cycles = reachable cycles in the bank; layouts = Jack-and-blank layouts (Q, K, A as H; a Jack-only class "
             "counts once); rank-blind = layouts where every Q/K/A order loops; deals = infinite equal deals by the paper's "
             "rule (exact). 'listed' = lines in the master (rank-blind members are partly listed; not a count).\n\n"
             "| courts | size | cycles | layouts | rank-blind layouts | deals | listed in master |\n|---|---|---|---|---|---|---|\n")
    for c, n, cy, la, rb, de, li in rows: fo.write(f"| {c} | {n} | {cy:,} | {la:,} | {rb:,} | {de:,} | {li:,} |\n")
print(f"done, {len(rows)} rows, {time.time() - t0:.0f} s", flush=True)

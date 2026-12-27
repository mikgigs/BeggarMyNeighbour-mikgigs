"""Rebuild REDUCED_RANKS_FINDINGS.md from results_subsets.tsv (complete searches of packs without some court ranks).
Rerun after more searches finish: the tables grow, the text sections stay."""
import csv, collections, itertools, math, os, datetime

rows = list(csv.DictReader(open("results_subsets.tsv"), delimiter="\t"))
by = collections.defaultdict(dict)
for r in rows:
    by[(int(r["c"]), r["ranks"])][int(r["n"])] = r

def planned(c, S):
    k = c * len(S); o = math.factorial(k) // math.factorial(c) ** len(S)
    if o > 4096: return []
    return [n for n in range(max(4, k + k % 2), 53, 2) if n >= k + 2]

order = [(c, "".join(S)) for c in (1, 2, 3, 4) for r in (1, 2, 3) for S in itertools.combinations("JQKA", r)]
total_inf = sum(int(r["infinite"]) for r in rows if r["infinite"].isdigit())
now = datetime.datetime.now().strftime("%Y-%m-%d %H:%M")

L = []
L.append("# Packs with reduced ranks: complete searches\n")
L.append(f"Updated {now} by `linux/make_reduced_report.py`. Rerun the script to refresh the tables.\n")
L.append("Idea: Mihail Georgiev (leave out some court ranks, to understand the full game).\n")
L.append("## What was searched\n")
L.append("A pack has `c` copies of each rank in a set `S` of court ranks (J=1, Q=2, K=3, A=4 as usual), the rest blanks, "
         "`n` cards, `n/2` in each hand, left hand leads. Every equal deal is played (`subset_enum.cu`, GPU). A game passing "
         "30,000 cards is a candidate, and every candidate is replayed in Python until a position repeats (`verify.py`). "
         "Only the replayed deals are counted as infinite. Deals are saved in `linux/inf/c_S_n.txt`.\n")
L.append("Validation before use: the engine reproduces the published complete counts for full packs: c=1 n=18: 14 infinite, "
         "longest 212; c=1 n=52: 240, longest 4,732; c=2 n=24: 36, longest 712; c=2 n=28: 46, longest 1,257.\n")
L.append(f"Progress: {len(rows)} of {sum(len(planned(c, S)) for c, S in order)} planned searches done "
         f"(searches above 3e11 deals are not planned). {total_inf:,} infinite deals verified in all.\n")

L.append("## Main findings so far\n")
L.append("1. **Jacks are not needed.** Packs with only Queens, only Kings or only Aces have infinite games at many sizes, "
         "and so do Q/K/A packs without Jacks (c=1 from 24 cards). The J- junction of all known full-pack cycles is "
         "not a requirement of looping in general.\n")
L.append("2. **Empty sizes are common in every kind of pack.** Many packs have infinite games at most sizes but none at some sizes "
         "in between (tables below). Example: 3 Jacks only: none at 46 and 50; 3 Kings only: none at 44, 46, 50. So the "
         "3-court gaps of the full pack at 42 and 50 look like the ordinary sporadic kind.\n")
L.append("3. **Pile-tail lemma** (proved, and checked on 86,778 decks and 5,557,937 cycle positions, full and reduced packs, "
         "no exception). In a cycle every hand ends with the last pile it won, and a won pile ends with the winner's court "
         "followed by exactly its penalty in blanks. So every hand in a cycle ends in `J-`, `Q--`, `K---` or `A----` "
         "(or is a part of such a tail of at most 3 blanks). Consequences: a 2-card smallest hand is `J-` or `--`; a 3-card "
         "one is `?J-`, `Q--` or `---`; a small hand `J--` can never occur in a cycle. In packs without Jacks the smallest "
         "hands are `Q--`, `-Q--`, `K---`, `----A----`, `--Q--`, i.e. the same rule with another court. Script: "
         "`check_tail_lemma.py`.\n")
L.append("4. **Balanced cycles exist** in complete data: with one of each court at 52 cards, one cycle never lets the smaller hand "
         "fall below 14 cards. With three Kings only at 52 cards, one cycle has smallest hand 16.\n")
L.append("5. None of these are standard-pack games, and none are in `ALL_INFINITE_DECKS_MASTER.txt` (which holds only packs "
         "with all four ranks). Whether such counts were published before is not known to us; Andorno et al. use 4 copies "
         "of R ranks, a different family, and Paulhus (1999) built games with reduced packs.\n")

L.append("## Infinite deals by pack and size\n")
L.append("Each line: sizes searched; then `size: infinite deals (cycles)` for every size with infinite deals. "
         "Sizes searched without any infinite deal are listed as empty.\n")
for c, S in order:
    d = by.get((c, S), {})
    if not d: continue
    sizes = sorted(d)
    inf = [f"{n}: {d[n]['infinite']} ({d[n]['cycles']})" for n in sizes if d[n]["infinite"] not in ("0", "?")]
    empty = [str(n) for n in sizes if d[n]["infinite"] == "0"]
    pl = planned(c, S)
    status = "complete" if set(pl) <= set(sizes) else f"{len(sizes)} of {len(pl)} sizes"
    L.append(f"- **c={c}, {S}** (sizes {sizes[0]}-{sizes[-1]}, {status}): " + ("; ".join(inf) if inf else "no infinite deal")
             + (f". Empty: {', '.join(empty)}" if inf and empty else "") + "\n")

L.append("\n## Longest finite game by pack and size (cards played)\n")
for c, S in order:
    d = by.get((c, S), {})
    if not d: continue
    L.append(f"- c={c}, {S}: " + ", ".join(f"{n}: {d[n]['longest_finite']}" for n in sorted(d)) + "\n")

L.append("\n## Not yet run\n")
L.append("Searches above 3e9 deals were paused to give the GPU to the 42-card smallest-hand search (`minhand_enum.cu`, "
         "`mh42/report.txt`): mainly 3 copies of three ranks and 4 copies of two ranks at the larger sizes, about 3.4e12 deals "
         "or a day on one GPU. Resume with `python3 run_subsets.py 3e11` (it skips finished searches).\n")

open("REDUCED_RANKS_FINDINGS.md", "w").write("".join(L))
print("wrote REDUCED_RANKS_FINDINGS.md:", len(rows), "searches,", total_inf, "infinite deals")

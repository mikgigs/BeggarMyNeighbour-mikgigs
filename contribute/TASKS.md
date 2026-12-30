# Open tasks for volunteers

Two kinds of work are open. Both split into independent pieces, and every result is checked by replay before it enters
the lists. **Before you start, open an issue naming the task and the range you take**, so that no work is repeated.

## The map of infinite games (new, 2026-12-30)

Small random tasks for the full pack at 36 to 52 cards, no reservation needed: [`cycle_map/`](cycle_map/README.md).

## 0. The balanced census of the standard pack (new, 2026-12-29)

Every cycle of the 52-card pack whose two hands both stay long (smaller hand at least 18 cards): the class of C. D. Long's
six-trick cycle, which all our earlier searches missed. 4,097 chunks of 1,024 pieces, any CPU. Instructions, claims and
the check of your build: [`BALANCED_52.md`](BALANCED_52.md).

### 0b. The mid-hand census of the standard pack (exact census: open idea; the project runs a hunt)

The complementary class: 52-card cycles whose smaller hand has 3 to 17 cards. We know 48 such cycles,
all with the smallest hand `Q--`. Same program, same piece numbering, other bounds:

    env M0MIN=3 M0MAX=17 SPLITK=14 NOWEIGHT=1 USTEP=7105 UOFF=<k> ./lcbal 52 > X<k>.txt

7,275,384 pieces in 7,105 interleaved chunks (k = 0 … 7104), about 1,024 pieces each. The pieces are much heavier than
in the balanced census. The project does not run this exact census; if you want to, open an issue first, so that a quick
check piece and a claim list can be set up. The project runs a **hunt** of this class instead (chunks `M0000` to `M7104`,
the learned cuts and a budget per piece, not exhaustive; **on hold since 2026-12-30**): see [`BALANCED_52.md`](BALANCED_52.md#the-mid-hand-hunt) and
[`results/mid_hunt_52/PROGRESS.md`](../results/mid_hunt_52/PROGRESS.md).

## 1. Complete (brute-force) searches of reduced packs

A reduced pack has only some of the court ranks, for example four Jacks and four Aces with the rest blank. A complete search
plays **every** deal of the pack with equal hands. It gives the exact number of infinite deals and the longest finite game.
These searches are already done for the sizes listed in
[`results/brute_exact_20261223/exact_counts.tsv`](../results/brute_exact_20261223/exact_counts.tsv). The ones below are not.

### Chunks of about 12 GPU-hours

The 101 searches below are cut into **13,150 chunks of about 12 hours each on one RTX 5070 Ti**, about 158,000
GPU-hours in all (10 to 14 hours by our
estimate; a real chunk can take half or twice that). The searches are listed in [`chunks.tsv`](chunks.tsv), one line per
piece with its exact command. Small searches are packed several to a chunk, and large ones are split over several chunks.
The file is written by [`make_chunks.py`](make_chunks.py).

1. Pick a free chunk (`C00000` to `C13149`; the small searches come first) and **open an issue to claim it**.
2. Build the program, [`code/gpu_bmn/subset_enum2.cu`](../code/gpu_bmn/subset_enum2.cu) (CUDA, any recent NVIDIA GPU):

   ```bash
   nvcc -O3 -arch=native -o subset_enum2 code/gpu_bmn/subset_enum2.cu
   ```

3. Run every line of your chunk, for example:

   ```bash
   grep -P '^C00042\t' contribute/chunks.tsv | cut -f8 | bash
   ```

   Each command is `subset_enum2 N COURTS 20000 OUT START COUNT`. It plays the deals with index START to START+COUNT-1
   and keeps every game longer than 20,000 cards as a candidate in OUT. A range can be stopped and split, but please
   report exactly which ranges were played.
4. Send the summary line that each command prints, and the candidate files, in a pull request or an issue. The candidates
   are replayed to an exact repeat with [`code/gpu_bmn/plan/reduced_check.py`](../code/gpu_bmn/plan/reduced_check.py).

A search counts as complete only when its ranges cover every deal with no gap and no overlap.

### The searches

*GPU-hours* are on one RTX 5070 Ti, estimated from the finished searches. *Deals* is the number of equal deals in the pack.

**Small: under one GPU-hour each (53 searches, packed into one chunk with a few medium ones)**

| Pack (courts; the rest blank) | Sizes (cards) | Deals per search |
|---|---|---|
| JJJJAAAA, JJJJKKKK, JJJJQQQQ, KKKKAAAA, QQQQAAAA, QQQQKKKK | 38, 40, 42, 44, 46, 48, 50, 52 | 3.4×10⁹ to 5.3×10¹⁰ |
| JJJQQQAAA | 32, 34 | 4.7×10¹⁰, 8.8×10¹⁰ |
| JJJQQQKKK | 32 | 4.7×10¹⁰ |
| QQQQKKKKAAAA | 24, 26 | 9.4×10¹⁰, 3.3×10¹¹ |

**Medium and large: 1 to 171 GPU-hours each (20 searches)**

| Pack | Size | Deals | GPU-hours | Chunks |
|---|---|---|---|---|
| QQQQKKKKAAAA | 28 | 1.1×10¹² | 1.5 | 1 |
| JJJQQQKKK | 42 | 7.5×10¹¹ | 3 | 1 |
| JJJJQQQQKKKK | 30 | 3.0×10¹² | 4 | 1 |
| QQQQKKKKAAAA | 30 | 3.0×10¹² | 4 | 1 |
| JJJQQQKKK | 44 | 1.2×10¹² | 5 | 1 |
| QQQKKKAAA | 44 | 1.2×10¹² | 5 | 1 |
| JJJJKKKKAAAA | 32 | 7.8×10¹² | 12 | 1 |
| JJJKKKAAA, JJJQQQAAA, JJJQQQKKK | 52 | 6.2×10¹² | 31 each | 3 each |
| JJJJKKKKAAAA, QQQQKKKKAAAA | 34 | 1.9×10¹³ | 31 each | 3 each |
| JJJJKKKKAAAA, JJJJQQQQAAAA, JJJJQQQQKKKK, QQQQKKKKAAAA | 36 | 4.3×10¹³ | 75 each | 6 each |
| JJJJKKKKAAAA, JJJJQQQQAAAA, JJJJQQQQKKKK, QQQQKKKKAAAA | 38 | 9.4×10¹³ | 171 each | 14 each |

The chunks of the small searches are packed with some medium ones, so a chunk number does not match one row here.

**Heavy: 370 to 18,000 GPU-hours each (28 searches)**. Four of each of three court ranks: JJJJKKKKAAAA, JJJJQQQQAAAA,
JJJJQQQQKKKK and QQQQKKKKAAAA. These are the real volunteer work, for many GPUs over a long time.

| Size (cards) | 40 | 42 | 44 | 46 | 48 | 50 | 52 |
|---|---|---|---|---|---|---|---|
| Deals per search | 1.9×10¹⁴ | 3.8×10¹⁴ | 7.3×10¹⁴ | 1.3×10¹⁵ | 2.4×10¹⁵ | 4.2×10¹⁵ | 7.2×10¹⁵ |
| GPU-hours per search | 370 | 770 | 1,500 | 3,000 | 5,600 | 10,000 | 18,000 |
| Chunks per search | 31 | 64 | 129 | 248 | 463 | 841 | 1,487 |

## 2. The 100,000 longest finite games

[`results/longest_games/top100k_turns_tricks_deck.txt`](../results/longest_games/top100k_turns_tricks_deck.txt) holds the
100,000 longest finite games of the standard pack that we know. Each line is `cards tricks deck`. The list runs from the
record of 8,344 cards down to 3,308 cards. Any game longer than the last entry improves it.

Find long games with any program you like. Then replay them and merge them into the list:

```bash
python contribute/check_long_games.py my_games.txt           # replay: the length of each game
python contribute/check_long_games.py my_games.txt --merge   # also merge into the top list
```

Each line of `my_games.txt` is a 52-character deck: the first player's 26 cards, then the second player's, top card first,
`-` for a blank. A `cards tricks` prefix is optional. Send the updated list, or only your games, in a pull request.

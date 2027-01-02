# Fill the map of infinite games

Take a small task, run it on your computer, and paint a part of the [map](../../results/cycle_map/README.md). The full pack
(4 A, 4 K, 4 Q, 4 J and blanks) from 36 to 52 cards is cut into 7 to 12 million pieces per deck. Every infinite cycle lies in exactly one piece.

## Quick start

You need git, Python 3 and gcc with OpenMP (Linux, macOS or WSL; native Windows with MinGW is not tested yet). The whole repository is large,
so get only the part you need (about 70 MB):

```bash
git clone --depth 1 --filter=blob:none --sparse https://github.com/mikgigs/BeggarMyNeighbour-mikgigs
cd BeggarMyNeighbour-mikgigs
git sparse-checkout set contribute results/cycle_map code/linux/census_lazy/balanced
```

Then, from the top folder of the repository:

```bash
python contribute/cycle_map/task.py --run
```

This draws a task at random and runs it on all cores. At the end it prints the name of a small result file. Send that file in a
pull request, into `results/cycle_map/<cards>/`. You do not have to reserve a task. If two people run the same one, the second result
checks the first. Stopped in the middle? Run the task again by its name, and it continues:

```bash
python contribute/cycle_map/task.py --run 36-L1-M0005 --threads 4
```

Choose for yourself with `--deck 36` and `--kind P`, `L` or `H`; `--list` shows what is open.

## The tasks

**Volunteers always search without cuts.** Take what you like, a promising place or any other piece: every piece that finishes is proved, and nobody has to run it again. The tool draws a P task in 60 %,
an L task in 25 % and an H task in 15 % of the cases. The kinds F and R are quick looks that the project runs itself; they prove nothing and are not for volunteers.

| Kind | What it does | What it gives |
|---|---|---|
| **P** promising | pieces that hold known cycles, or lie next to them, or at a place that holds cycles in another deck, **without cuts** | the best chance of new cycles, and proved pieces |
| **H** heavy | one subpiece of a heavy promising piece, **without cuts**, on all cores | a look where most known cycles are |
| **F** fast look | a chunk of the deck with all learned cuts | a quick first look everywhere |
| **L** light pieces | a chunk of the deck **without cuts**, up to a limit that grows by 4 at every level | the proved area grows from light to heavy |
| **R** random round | 1,024 random open pieces, branches tried in a random order, one of four sets of cuts | a chance at cycles that the other searches do not reach |

**Why not only the promising pieces?** Known cycles crowd together: at 52 cards the 625,749 known cycles lie in 22 of 11.5 million pieces, and the
neighbouring decks often point at the right piece. But many of the known cycles were grown from one deck to the next, so this can
mislead, and at 42 cards the neighbours pointed at none of the pieces with a smallest hand of 3 to 17. So the whole deck gets its
turn as well. The cuts are fast, but they were learned from known cycles: the 14 cycles behind 972 equal deals found
on 2026-12-30 and 31 break them. Only a piece finished without cuts is proved.

The random order matters. The piece with the six-trick cycle at 52 cards needs more than 1,000 million positions in the fixed order with two
of the cuts, but in small tests about one in five random rounds of 10 million positions reached the cycle.

**How the promising list is ranked.** For every place we count in how many of the four decks one or two cards away it holds known
cycles. Places with a score of 3 or 4 and no known cycle come first, then the pieces that hold cycles, then the rest. P tasks are drawn mostly from the top of the list.
Pieces estimated above 5,000 million positions ([sizes](../../results/cycle_map/sizes/README.md)) are left out: they are heavy. The H tasks open them in portions.

**Heavy pieces in portions (H).** From 44 cards up, nearly all known cycles lie in pieces of more than 1,000,000 million positions. Such a piece is
cut into up to 1,024 subpieces: each fixes the next 10 places of the first hand, `b` for a blank and `c` for a court card. The known cycles sit in very few of them, at 52 cards
in 126 of about 43,000. [`subpieces.tsv`](../../results/cycle_map/subpieces.tsv) lists the subpieces worth a search first:

- those that hold known cycles;
- those that hold them at the same place of a deck two or four cards away;
- the neighbours: subpieces, also of adjoining pieces, that differ by one blank more or less from at least two subpieces with known cycles (`close`: from three or more).

```bash
python contribute/cycle_map/task.py --run --kind H --deck 46
```

The program shows the size before it starts, cuts the subpiece again into up to 128 parts, and prints a line after each part. Stop it with Ctrl+C and
start it again by its name: finished parts are kept. A finished subpiece is proved for good. The whole piece counts as solved only when all its subpieces are.
The project's graphics card starts with 52 and 50 cards, so without `--deck` the tool draws H tasks from 42 to 48 cards.

**What the promising places gave so far (2026-12-31).** 300 of 1,135 are solved. The 42 with known cycles held exactly the cycles we knew. The other 258, chosen
because a neighbour holds cycles, were all empty. So a neighbour is a hint, not a promise. An empty piece is a result too: it is closed for good.

## How long does it take?

A light task (L) of the first level at 36 cards takes roughly 20 minutes on one core, and less on more cores. A P task has up to
four pieces of up to 5,000 million positions, which can mean about 15 minutes a piece on one core, sometimes more. One piece runs on one core.
The time of an H task depends on its size, which is shown first: 8 cores search roughly 15 million positions a second in these pieces, so 10,000 million take about 10 minutes and 100,000 million about 2 hours. Since 2027-01-01 the program is faster than that in many heavy pieces, mostly in class M, and it then counts fewer positions than the size shown.
You can stop at any time and continue later.

## New cycles

The program tells you when a piece holds more cycles than we know. We replay every cycle until the position repeats
before it enters the lists. A new cycle puts its piece and the neighbouring places at the top of the P list.

## What the project runs itself

The project looks at whole decks with a [fast mode](../../code/linux/census_lazy/balanced/README.md) that keeps every known cycle but proves nothing, and runs the heavy promising pieces without cuts on a
graphics card. The volunteer tasks close the pieces for good, whatever the fast mode finds.

## Files

`task.py` gives out and runs tasks, `decks.py` holds the numbering, `state.py` reads the results, `paint.py` draws the maps,
`priority.py` builds the lists in `priority/`, `weights.py` draws the heat maps of the weight. The search program is [`lcbal.c`](../../code/linux/census_lazy/balanced/README.md).
A result holds a check value over the positions of all its pieces, so two runs of a task with the same version of the program are easy to compare.
The light pieces (L) run with `RANKS=2` and the others with `RANKS=1`: the same cycles, but a different number of positions.

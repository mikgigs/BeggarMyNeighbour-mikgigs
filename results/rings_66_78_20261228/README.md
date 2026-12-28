# Rings above 64 cards, and the pattern table of the `J-` class at every size (2026-12-28)

**Above 64 cards.** The earlier ring runs stopped at 64. `code/linux/cyckeys.c` handles at most 64 cards: it reports a
longer position as finite, so it cannot be used above 64. Rebuilt with room for 128 cards, the full-pack rings exist up
to **78 cards** with the known blocks (none at 80-140), and every one of them is a cycle.
- 7,379 new cycles at 66-78 (`new_cycles.txt.gz`, `key pack n tricks reach`):

  | n | 66 | 68 | 70 | 72 | 74 | 76 | 78 |
  |---|---|---|---|---|---|---|---|
  | new | 3,942 | 1,775 | 605 | 443 | 413 | 174 | 27 |

- Of these, 1,983 are full-pack cycles, 5,388 are in 14 reduced packs (rings up to 78) and 8 are in packs without Jacks
  (rings up to 68). They replay into their own cycles and are in none of the banks.
- Banks: the main bank got +1,991 (full pack and packs without Jacks; eleventh batch, 10,061,230) and the generated bank
  +5,388 (4,202,352). Reach `unknown`.

**Blocks are local.** In 36,000 blocks of 12,000 sampled rings (34, 40, 46, 52), each block's free courts are the same
inside the ring as when the block is played alone against `J-` (`skelpat2.c`, MAXC 128: skelpat + the input position
with its free courts starred). So a ring's structure is fixed by its blocks. The **block-word cycle** is the three
blocks' court words with free courts written `*`, taken up to rotation.

**The table** (`block_word_cycles_fullpack.tsv`: first size, last size, sizes).
- The full-pack rings at every size, from the 23,029 known strict blocks by arithmetic alone (ranks add up to the pack,
  lengths to n - 3).
- 234 block-word cycles in all, from 28 to 78 cards; the most (128) are at 52.
- 43 of them appear only above 52 (first sizes 54-72).
- Rings sampled for every (size, block-word cycle) cell (1,310 cells) give 179 patterns. 200 block-word cycles give one
  pattern each and 34 give two (two rotations, depending on the blanks).
- The patterns not in the census at 24-52 are exactly the 28 of `results/patterns_54_64_20261228/` and one more, at
  66-78: `*AJQQJQQJKKAK/K*J` (frame `*AJ|_|_KKAK/K*J`, slots `QQJ` + `QQJ`, 6 cycles).

**Reading.** With the known blocks, the `J-` class of the full pack has a finite pattern list. It ends at 78 cards and
adds 29 patterns above 52, all of them known frames with new slot pairs. The list rests on the block lists: blocks with
at most 6 courts are complete (none above 20 blanks); blocks with 7-12 courts are not, and the big-block search may add
to it. The 6-step size rule is not a property of single blocks: adding 6 blanks anywhere in a block keeps it strictly
periodic for 1 of the 23,029 blocks.

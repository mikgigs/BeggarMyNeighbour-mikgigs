# Infinite games in numbers

How long is a loop? Which is the shortest, which is the longest? How many cards can one trick have? This page collects the records and the common
cases among the **26,406,783** infinite cycles we know, over 400 packs. Of these, 11,583,691 belong to the *full pack*: four Jacks, Queens, Kings and Aces, and any number of
blanks.

An infinite game always ends up in a **loop** (a *cycle*): a position comes back, and from there everything repeats. Cards are written `J`, `Q`, `K`, `A`, and `-` for a blank; `/` stands
between the two hands, and the first hand plays first. The records are records among the *known* loops, unless the text says "proved".

- [Records](#records) · [Common lengths](#the-most-common-lengths) · [Big tricks](#the-biggest-trick) · [Into the loop](#how-soon-a-game-falls-into-its-loop)
- [The 36-card pack](#why-the-36-card-pack-has-119-million-infinite-deals) · [The two missing sizes](#two-missing-sizes-three-of-each-court-with-42-and-50-cards)
- [Frames, patterns, skeletons](#frames-words-patterns-and-skeletons) · [What is known completely](#what-is-known-completely)

## Records

| | Record | Cards | Example |
|---|---:|---:|---|
| **Longest loop** | **8,658 tricks**, 76,482 cards played | 36 | `--A-A-A-A-J--J--J-/K-K-K-K-Q-Q-Q-Q-J-` |
| **Shortest loop**, full pack | **6 tricks**, 38 cards played (proved: none is shorter) | 52 | `----J-K-J--AK-----J----J-/QK-A-----Q---Q-A---QK-A----` |
| Shortest loop, any pack | 2 tricks, 6 cards played | 6 | `--J-/J-` |
| Biggest trick, full pack | 45 cards | 70 to 78 | `--------------------------------------------J--A-AA-AKKJ--K-KQ-QQQJ-/J-` |
| Most courts in one trick | 13 of the 16 | 36 | the longest loop |
| Most tricks won in a row by one player, full pack | 7 | 36 | the longest loop |
| Most even hands, full pack | neither hand ever has fewer than 22 of the 52 cards | 52 | the 6-trick loop |

**Why can a loop be so long?** In the longest one, the cards are back in the same places after only 481 tricks, if we look at Jacks and blanks and call every Queen, King and Ace just "a court".
But those twelve courts have changed places with each other. It takes **18** such laps until every one of them is home again: 18 × 481 = 8,658.

## The most common lengths

![The most common loop lengths](lengths.png)

Seven lengths, 30, 33, 36, 60, 66, 72 and 78 tricks, hold **88%** of all known loops of the full pack. All known loops of this pack together have only 126 different lengths.

The reason is the same as for the longest loop. In many of these games the places of the Jacks and the blanks repeat after a short lap, for example of 6, 10 or 11 tricks, and the other courts need several laps to
come home. So the full length is a multiple of a short lap. And because these courts can be given out in very many ways, one short lap gives a great number of loops of the same length.

## The biggest trick

![The biggest trick of each loop](biggest_trick.png)

In most loops the biggest trick has 13 to 15 cards, or 21. The record of 45 comes from large packs: in the example above, 43 blanks go down one after another before the first court, a Jack, turns up.

## How soon a game falls into its loop

![Tricks before the loop](before_the_loop.png)

All 9,055 known infinite deals of the standard pack, 26 cards each, are in their loop after **one to six tricks**. There is no long journey: an infinite deal is almost a piece of its loop from the start. Their
loops have 6, 31, 39, 52, 56, 62, 78, 81 or 156 tricks; 6,591 of the deals, nearly three in four, go into loops of 156.

## Why the 36-card pack has 119 million infinite deals

![Known infinite deals by pack size](deals_36.png)

With 36 cards we know **118,969,092** infinite deals with equal hands. That is nine in ten of all those known for the full pack from 24 to 52 cards. With 38 cards there are only 74,123.

The explanation is a card that is never fully paid. A Queen asks for 2 cards, a King for 3, an Ace for 4. In some games every such payment is cut short: after at most one blank, another court
turns up. Then nobody ever finds out whether the card was a Queen, a King or an Ace. **All twelve can change places, and the game still never ends.**

Here is such a deal, with `H` for a Queen, King or Ace:

```
--H-H-H-JH-H-H-H-H/H-H-H-H--J--J--J--
```

Four Queens, four Kings and four Aces can be put in the places of the `H` in 12! / (4! × 4! × 4!) = **34,650** ways. Each way is a different infinite deal. With 36 cards there are **3,430** such layouts, so

> 3,430 × 34,650 = 118,849,500 deals, which is 99.9% of all those known at this size.

| Cards | 28 | 30 | 32 | 34 | **36** | 38 and more |
|---|---:|---:|---:|---:|---:|---:|
| Layouts in which the names do not matter | 4 | 50 | 60 | 218 | **3,430** | none known |

Loops of this kind exist in larger packs too, but there no deal with equal hands is known to lead into them. Why this stops after 36 cards is an open question.

## Two missing sizes: three of each court, with 42 and 50 cards

Take packs with the same number of Jacks, Queens, Kings and Aces: one of each, two, three or four. For every even size up to 52 cards, the question "is there an infinite deal with equal hands?" has an
answer, **except for two**: three of each court with **42** cards, and with **50** cards.

| Of each court | Infinite deals with equal hands | None, proved | Not known |
|---:|---|---|---|
| 1 | 18, 30 to 52 | all other even sizes | |
| 2 | 14 to 18, 24, 28, 38, 44 to 50 | all other even sizes | |
| 3 | 24 to 40, 44 to 48, 52 | below 24 | **42, 50** |
| 4 | 24 to 52 | below 24 | |

**Are the two sizes really empty, or have we not looked well enough?** Nobody knows, and the two cases are not alike:

- **42 cards:** we know no loop at all, with any hands. With 41 cards we know one, with 43 cards five. About 18 million million random deals were played, and every position in which one hand has two or three cards: all these games end.
- **50 cards:** 192 loops are known. But we played them backwards, and no deal with equal hands leads into any of them.

An empty size is nothing strange: with two of each court, ten of the even sizes from 20 to 52 cards have no infinite deal, 52 among them. Each was settled by playing every deal. Here that is out of reach: there are about 4 × 10<sup>15</sup> equal
deals with 42 cards and 4.5 × 10<sup>16</sup> with 50.

So finding *one* infinite deal would settle a size at once, but showing that there is *none* is much harder. Either every deal must be excluded, or somebody must find a mathematical reason why no loop
fits. We know no such reason. We do know that the loops of the neighbouring sizes do not help: making their runs of blanks longer or shorter never gave a loop with 42 or 50 cards. An infinite deal there would belong to a
family that nobody has seen yet.

## Frames, words, patterns and skeletons

Millions of loops are built from a few forms, as sentences are built from a few sentence forms ([introduction](../../docs/explained/grammar.md)). For the full pack with 24 to 52 cards, even sizes:

| Level | What it is | How many | Example: the first known infinite game |
|---|---|---:|---|
| **Frame** | the order of the courts, with gaps `_` for words | **33** | `*QJ\|_\|_QKQK/K*J` |
| **Word** | fills a gap; it always ends with a Jack | **29** | `AKAAJ` and `J` |
| **Pattern** | a frame with its words | **190** | `*QJAKAAJJQKQK/K*J` |
| **Skeleton** | a pattern with the blanks in place | **9,264** | the places of the 36 blanks |
| **Loop** | every `*` gets a name | **4,940,478** | 62 tricks |
| **Deal** | equal hands, leading into a loop | **132,960,199** | 30 deals |

`*` is a court whose name does not matter, because it is never fully paid.

- **The words are short.** The most common kinds are `J` alone, one court and a Jack (`*J`, `QJ`, `KJ`, `AJ`), and runs such as `QQQJ` or `AAAJ`. The longest have eight cards.
- **A few frames do most of the work.** `**K**J|_|_K/KJ` gives 29 patterns, `**J|_|_K/K*J` gives 25, and `******J|_|_/J`, in which only the Jacks matter, gives 16.
- **Words can usually change places.** Put the first word into the second gap and the second into the first, and in most cases the result is again the pattern of a loop.
- **Most patterns live at several sizes.** 160 of the 190 occur at more than one pack size. Two patterns in which only the Jacks matter run from 28 or 30 cards up to 52.
- **Larger packs allow richer patterns:** 21 patterns with 34 cards, 50 with 36, and 104 with 52.
- **Not all fit.** 165 patterns have a frame with two gaps. The other 25 do not; the 6-trick loop is one of them.

## What is known completely

- **By size:** all loops of the full pack with 19 to 32 cards, and with 34 ([map](../cycle_map/README.md)).
- **By length:** all loops of up to **12 tricks** of the full pack, at every size from 16 to 78 cards, so also for the standard pack. The search for 13 tricks is next ([details](../court_orders_20261230/README.md)).

## Files

`facts.tsv` (records and counts, for all packs and for the full pack), `deals.tsv` (the standard pack). Made by [`make_numbers.py`](make_numbers.py) and [`facts.c`](facts.c) from the
[cycle bank](../cycle_bank/README.md).

[Back to the main page](../../README.md)

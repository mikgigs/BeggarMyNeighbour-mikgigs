# Infinite games of Beggar-My-Neighbour

[![Paper 1 DOI](https://img.shields.io/badge/paper%201-10.5281%2Fzenodo.25635177-blue)](https://doi.org/10.5281/zenodo.25635177)
[![Paper 2 DOI](https://img.shields.io/badge/paper%202-10.5281%2Fzenodo.25693402-blue)](https://doi.org/10.5281/zenodo.25693402)
[![Paper 3 DOI](https://img.shields.io/badge/paper%203-10.5281%2Fzenodo.25693775-blue)](https://doi.org/10.5281/zenodo.25693775)
![Infinite decks](https://img.shields.io/badge/infinite%20decks-46%2C510%2C566-257de0)
![Distinct cycles](https://img.shields.io/badge/distinct%20cycles-26%2C410%2C980-257de0)
![Packs](https://img.shields.io/badge/packs%20studied-400-257de0)
[![Pack sizes solved](https://img.shields.io/badge/pack%20sizes%20solved-6%20of%2015%20%2840%25%29-brightgreen)](#which-decks-are-solved)
[![Quick search finished](https://img.shields.io/badge/quick%20search%20finished-24%20to%2042%20cards-brightgreen)](results/cycle_map/README.md#the-quick-search-every-deck-up-to-42-cards)
[![52 cards, long hands, full search](https://img.shields.io/badge/52%20cards%2C%20long%20hands%2C%20full%20search-37%20of%204%2C194%2C880%20%28%3C0.1%25%29-orange)](results/balanced_census_52/PROGRESS.md)
[![52 cards, long hands, quick search](https://img.shields.io/badge/52%20cards%2C%20long%20hands%2C%20quick%20search-1%2C585%2C728%20of%204%2C194%2C880%20%2837.8%25%29-red)](results/cycle_map/README.md)
[![52 cards, medium hands, quick search](https://img.shields.io/badge/52%20cards%2C%20medium%20hands%2C%20quick%20search-5%2C342%2C861%20of%207%2C275%2C384%20%2873%25%29-red)](results/rough_pass_52/PROGRESS.md)
[![Census maps](https://img.shields.io/badge/census%20maps-24%20to%2052%20cards-257de0)](results/cycle_map/README.md)
![Volunteers wanted](https://img.shields.io/badge/volunteers-wanted-orange)

> **Can a game of Beggar-My-Neighbour go on forever?** Yes, and not only once.
> This repository finds infinite games in bulk. It gives the lists, the programs that made them, and a checker you can run
> yourself.
>
> **[▶ Play an infinite game in your browser](https://mikgigs.github.io/BeggarMyNeighbour-mikgigs/)**

## The goal

Beggar-My-Neighbour (also Beggar-My-Neighbor, Strip Jack Naked or Beat Your Neighbour Out of Doors) is a two-player card game with no choices: the deal decides everything. John H. Conway asked whether
every game must end. Casella et al. answered him in 2024 with one deal that never ends.

We want to go further and **map every infinite game**:

- find all the loops (cycles) a game can fall into, for the standard 52-card pack and for any other pack;
- find every deal that reaches each loop;
- explain them all with a small **grammar** that generates the loops instead of searching for them.

Our search does not play deals at random. We search for the loops themselves, then play each loop backwards to the deals that
reach it. All of this ran as light background jobs on two consumer PCs.

### How it works

- 🧬 **[The grammar of infinite games](docs/explained/grammar.md)**: how a few sentence forms give millions of infinite games.
- 📼 **[The ring theory](docs/explained/rings.md)**: an infinite game is a loop of tape, and you can put any songs on it.
- 📖 **[Glossary](docs/glossary.md)**: the notation, the terms and the abbreviations, with an infinite game of six cards as an example.
- 🚫 **[Forbidden words](docs/forbidden_words.md)**: 308 short sequences of cards that never turn up in the infinite games of the full pack, though ordinary games are full of them.
- 📊 **[Infinite games in numbers](results/numbers/README.md)**: the longest and the shortest loop, the common lengths, why 36 cards have 119 million infinite deals, and two sizes where none is known.

## Which decks are solved?

<!-- map status -->
Full packs of every even size up to 34 cards are **solved**: all their infinite cycles are known. Unsolved: 36, 38, 40, 42, 44, 46, 48, 50, 52 cards. Most promising places searched so far: **588 of 2,028** ([map](results/cycle_map/README.md), [take part](contribute/cycle_map/README.md)).

| Cards | | Solved | Promising | Quick | Cycles |
|---:|:---:|---|---|---|---:|
| **24** | ✅ | <img src="docs/readme/bars/proved_24.svg" width="90" height="12" alt="100%">&nbsp;100% | <img src="docs/readme/bars/full_24.svg" width="90" height="12" alt="100%">&nbsp;100% | <img src="docs/readme/bars/quick_24.svg" width="90" height="12" alt="100%">&nbsp;100% | **10** |
| **26** | ✅ | <img src="docs/readme/bars/proved_26.svg" width="90" height="12" alt="100%">&nbsp;100% | <img src="docs/readme/bars/full_26.svg" width="90" height="12" alt="100%">&nbsp;100% | <img src="docs/readme/bars/quick_26.svg" width="90" height="12" alt="100%">&nbsp;100% | **20** |
| **28** | ✅ | <img src="docs/readme/bars/proved_28.svg" width="90" height="12" alt="100%">&nbsp;100% | <img src="docs/readme/bars/full_28.svg" width="90" height="12" alt="100%">&nbsp;100% | <img src="docs/readme/bars/quick_28.svg" width="90" height="12" alt="100%">&nbsp;100% | **6,304** |
| **30** | ✅ | <img src="docs/readme/bars/proved_30.svg" width="90" height="12" alt="100%">&nbsp;100% | <img src="docs/readme/bars/full_30.svg" width="90" height="12" alt="100%">&nbsp;100% | <img src="docs/readme/bars/quick_30.svg" width="90" height="12" alt="100%">&nbsp;100% | **183,336** |
| **32** | ✅ | <img src="docs/readme/bars/proved_32.svg" width="90" height="12" alt="100%">&nbsp;100% | <img src="docs/readme/bars/full_32.svg" width="90" height="12" alt="100%">&nbsp;100% | <img src="docs/readme/bars/quick_32.svg" width="90" height="12" alt="100%">&nbsp;100% | **627,272** |
| **34** | ✅ | <img src="docs/readme/bars/proved_34.svg" width="90" height="12" alt="100%">&nbsp;100% | <img src="docs/readme/bars/full_34.svg" width="90" height="12" alt="100%">&nbsp;100% | <img src="docs/readme/bars/quick_34.svg" width="90" height="12" alt="100%">&nbsp;100% | **603,849** |
| **36** | 🔍 | <img src="docs/readme/bars/proved_36.svg" width="90" height="12" alt="25%">&nbsp;25% | <img src="docs/readme/bars/full_36.svg" width="90" height="12" alt="84%">&nbsp;233/277 | <img src="docs/readme/bars/quick_36.svg" width="90" height="12" alt="100%">&nbsp;100% | 417,833 |
| **38** | 🔍 | <img src="docs/readme/bars/proved_38.svg" width="90" height="12" alt="23%">&nbsp;23% | <img src="docs/readme/bars/full_38.svg" width="90" height="12" alt="49%">&nbsp;133/270 | <img src="docs/readme/bars/quick_38.svg" width="90" height="12" alt="100%">&nbsp;100% | 696,912 |
| **40** | 🔍 | <img src="docs/readme/bars/proved_40.svg" width="90" height="12" alt="22%">&nbsp;22% | <img src="docs/readme/bars/full_40.svg" width="90" height="12" alt="29%">&nbsp;72/246 | <img src="docs/readme/bars/quick_40.svg" width="90" height="12" alt="100%">&nbsp;100% | 625,296 |
| **42** | 🔍 | <img src="docs/readme/bars/proved_42.svg" width="90" height="12" alt="20%">&nbsp;20% | <img src="docs/readme/bars/full_42.svg" width="90" height="12" alt="22%">&nbsp;51/229 | <img src="docs/readme/bars/quick_42.svg" width="90" height="12" alt="100%">&nbsp;100% | 212,494 |
| **44** | 🔍 | <img src="docs/readme/bars/proved_44.svg" width="90" height="12" alt="19%">&nbsp;19% | <img src="docs/readme/bars/full_44.svg" width="90" height="12" alt="15%">&nbsp;32/213 | <img src="docs/readme/bars/quick_44.svg" width="90" height="12" alt="0%">&nbsp;0% | 32,894 |
| **46** | 🔍 | <img src="docs/readme/bars/proved_46.svg" width="90" height="12" alt="19%">&nbsp;19% | <img src="docs/readme/bars/full_46.svg" width="90" height="12" alt="12%">&nbsp;24/206 | <img src="docs/readme/bars/quick_46.svg" width="90" height="12" alt="0%">&nbsp;0% | 15,991 |
| **48** | 🔍 | <img src="docs/readme/bars/proved_48.svg" width="90" height="12" alt="18%">&nbsp;18% | <img src="docs/readme/bars/full_48.svg" width="90" height="12" alt="9%">&nbsp;18/200 | <img src="docs/readme/bars/quick_48.svg" width="90" height="12" alt="0%">&nbsp;0% | 214,895 |
| **50** | 🔍 | <img src="docs/readme/bars/proved_50.svg" width="90" height="12" alt="17%">&nbsp;17% | <img src="docs/readme/bars/full_50.svg" width="90" height="12" alt="7%">&nbsp;14/194 | <img src="docs/readme/bars/quick_50.svg" width="90" height="12" alt="0%">&nbsp;0% | 677,623 |
| **52** | 🔍 | <img src="docs/readme/bars/proved_52.svg" width="90" height="12" alt="16%">&nbsp;16% | <img src="docs/readme/bars/full_52.svg" width="90" height="12" alt="6%">&nbsp;11/193 | <img src="docs/readme/bars/quick_52.svg" width="90" height="12" alt="83%">&nbsp;83% | 625,749 |

✅ solved · 🔍 open

- **Solved:** pieces of the deck searched to the end, with nothing left out. At 100% the deck is solved. The light pieces come first, so the share of the work is much smaller.
- **Promising:** the same full search in the most promising pieces, to which the known cycles point.
- **Quick:** a fast search of the whole deck by rules learned from known cycles. It can miss cycles, so it does not solve a deck.
- **Cycles:** infinite cycles known; in bold, all that exist.
<!-- end map status -->

**Solved by length:** all infinite cycles of up to **12 tricks** are known, for the full pack at every size from 16 to 78 cards, so also for every even deck up to 52. No learned rule was used ([details](results/court_orders_20261230/README.md)).

**Two gaps:** with one, two, three or four of each Jack, Queen, King and Ace, every even size up to 52 cards is settled: it has an infinite deal with equal hands, or it is proved to have none. Only two sizes are missing: **three of each, with 42 and with 50 cards**. No infinite deal is known there. Whether they are really empty is an open question, and a harder one than finding a deal ([more](results/numbers/README.md#two-missing-sizes-three-of-each-court-with-42-and-50-cards)).

**[➡ The census maps: what is solved, what is open, and where the cycles are](results/cycle_map/README.md)**

[![Where the infinite cycles start, all decks](results/cycle_map/cycles/all_decks.png)](results/cycle_map/README.md)

One row for each kind of start, one column for each pack; the numbers are infinite cycles. Maps deck by deck:

- **Solved**, all cycles that exist: [24](results/cycle_map/cycles/map_24.png) · [26](results/cycle_map/cycles/map_26.png) · [28](results/cycle_map/cycles/map_28.png) · [30](results/cycle_map/cycles/map_30.png) · [32](results/cycle_map/cycles/map_32.png) · [34](results/cycle_map/cycles/map_34.png)
- **Open**, the known cycles: [36](results/cycle_map/cycles/map_36.png) · [38](results/cycle_map/cycles/map_38.png) · [40](results/cycle_map/cycles/map_40.png) · [42](results/cycle_map/cycles/map_42.png) · [44](results/cycle_map/cycles/map_44.png) · [46](results/cycle_map/cycles/map_46.png) · [48](results/cycle_map/cycles/map_48.png) · [50](results/cycle_map/cycles/map_50.png) · [52](results/cycle_map/cycles/map_52.png)
- **Open**, what is searched: [36](results/cycle_map/map_36.png) · [38](results/cycle_map/map_38.png) · [40](results/cycle_map/map_40.png) · [42](results/cycle_map/map_42.png) · [44](results/cycle_map/map_44.png) · [46](results/cycle_map/map_46.png) · [48](results/cycle_map/map_48.png) · [50](results/cycle_map/map_50.png) · [52](results/cycle_map/map_52.png)
- **All decks**: [how long the cycles are](results/cycle_map/README.md#how-long-the-cycles-are), in tricks
- **Odd decks**, 25 to 51 cards: [maps](results/cycle_map/odd/README.md)

## The cycle bank in numbers

**Newest, 2 January 2027: [878,874 new infinite cycles, and all cycles known with 31 cards or up to 12 tricks](NEWS.md)!** The day before: 508,583 new cycles, and an equal deal for fourteen packs.
Among them is a new family in which both hands stay long, and it gives 1,130 new infinite deals with equal hands, at 46 and 56 cards.
And 14 standard packs shuffled together can be dealt into two equal hands so that the game never ends.

**Last infinite deals found for the standard 52-card pack: 31 December 2026.** [204 new deals](NEWS.md#2026-12-31--204-more-infinite-deals-of-the-standard-52-card-pack), in 2 new cycles of 81 tricks. Known in all: [9,055 deals](results/standard_pack/deals_52_all.txt) in 273 cycles.

All news: [NEWS.md](NEWS.md).

| | |
|---|---:|
| Infinite decks in the master list, over all packs | **[46,510,566](results/decks)** |
| Distinct cycles in the cycle bank | **26,410,980** |
| [Packs covered](results/ALL_PACKS.txt) (different sets of courts, 6 to 78 cards) | **400** |
| Standard pack, 26 cards each: infinite deals | **[9,055](results/standard_pack/deals_52_all.txt)** |
| Cycles those deals enter | **273** |
| Full-pack census, 24 to 52 cards: infinite deals | **132,960,199** |
| … cycles found by the census | **4,940,478** |
| … reduced to skeletons → patterns → frames | **9,264 → 190 → 33** |
| Packs with one, two or three court ranks: searched exhaustively at every even size from 24 to 52 cards | **42 of 56** (75%) |
| … [exhaustive searches](results/brute_exact_20261223/README.md) of these packs, one for each pack and even size from 4 to 52 cards | **1,187 of 1,350** (88%) |

### From millions of deals to a grammar of 33 frames

![From deals to a grammar](docs/readme/hierarchy.png)

Each level of the hierarchy compresses the one above it. The 190 patterns and their 33 frames cover every known cycle of
the full pack with 24 to 52 cards, even sizes.

### Infinite deals by pack size

![Infinite deals by pack size](docs/readme/deals_by_size.png)

### Known cycles, by pack size

![Cycles by pack size](docs/readme/cycles_by_size.png)

### The 100,000 longest finite games

![The 100,000 longest finite games](docs/readme/longest_games.png)

| | Cards | Tricks | Deck (first player's 26 cards / second player's 26) |
|---|---:|---:|---|
| Highest entry, the world record (R. Nessler) | **8,344** | 1,164 | `---AJ--Q---------QAKQJJ-QK/-----A----KJ-K--------A---` |
| Lowest entry, no. 100,000 | **3,354** | 469 | `QQ--JK----A--Q----A-J-J---/K---QJ-----KKA---------A--` |

The full list is [`results/longest_games/top100k_turns_tricks_deck.txt`](results/longest_games/top100k_turns_tricks_deck.txt).
It includes the known historical records. **Anyone can improve it:** a game longer than 3,354 cards enters the list (see
[Volunteers wanted](#-volunteers-wanted)).

## Highlights

- 🃏 **[9,055](results/standard_pack/deals_52_all.txt)** infinite deals for the standard pack with equal hands, in **273** cycles of 6, 31, 39, 52, 56, 62, 78, 81 and 156 tricks; 6 tricks
  is proved to be the shortest possible [12].
- 🔁 A **complete census of cycles** for every full pack of even size up to **34 cards**, without any shortcut: 603,849 cycles at 34, and no
  other exists. Decks of 36 to 52 cards were searched with rules learned from known cycles, which is much faster but not complete. They are
  now searched again piece by piece without shortcuts, the most promising pieces first ([map and progress](results/cycle_map/README.md)).
- ⚡ A **fast search mode that keeps every known cycle**: all 183,336 cycles of the 30-card pack in 26 seconds. It is learned from known cycles,
  so it finds more of their kinds but proves nothing ([details](code/linux/census_lazy/balanced/README.md)).
- 🧬 A **generative grammar**: frames → patterns → skeletons → cycles → deals ([introduction](docs/explained/grammar.md)).
- 🧱 A **combination theorem**: long cycles are built by joining short periodic pieces, cut wherever the state of play is the same on
  every lap. See the [introduction](docs/explained/rings.md). A direct search for the pieces gave 130,414 new full-pack cycles, 48 of them at 52 cards
  ([details](code/linux/segments/crossing/README.md)). A piece with two Jacks gave 12 new cycles of the standard pack, reached from 768
  equal deals ([details](results/rings_engines_20261230/two_jack/README.md)), and adding courts one at a time gave 2 more, reached from
  204 ([details](results/court_growth_20261231/README.md)).
- ✅ Every listed deck has been replayed by an independent checker written from the rules alone.

## Papers

The PDFs are also in [`papers/`](papers/).

1. M. Georgiev, *Infinite games of Beggar-My-Neighbor: searching loops instead of deals*, preprint, Zenodo, 2026.
   [doi:10.5281/zenodo.25635177](https://doi.org/10.5281/zenodo.25635177) ·
   [PDF](papers/Georgiev_BMN_searching_loops_instead_of_deals_preprint.pdf)
2. M. Georgiev, *A generative grammar for infinite games of Beggar-My-Neighbour: pattern families, skeletons, cycles and equal deals*, preprint, Zenodo, 2026.
   [doi:10.5281/zenodo.25693402](https://doi.org/10.5281/zenodo.25693402) ·
   [PDF, version 3](papers/Georgiev_BMN_generative_grammar_preprint.pdf)
3. M. Georgiev, *Infinite games of Beggar-My-Neighbour from periodic blocks: a combination theorem*, preprint, Zenodo, 2026.
   [doi:10.5281/zenodo.25693775](https://doi.org/10.5281/zenodo.25693775) ·
   [PDF, version 2](papers/Georgiev_BMN_periodic_blocks_preprint.pdf)

## Check a result yourself

No trust needed: a deal is proved infinite by playing it until a position repeats. Python is all you need.

```bash
python code/verify_deals.py results/standard_pack/deals_52_all.txt        # standard pack, equal hands
python contribute/check_deals.py results/standard_pack/deals_cycle_B.txt  # any pack
```

## 🙋 Volunteers wanted

**Any computer helps, from a laptop to a cluster.** The searches split into independent, resumable pieces, and every cycle is
checked by replay before it enters the lists.

**The easiest way: fill the map.** One command draws a small task and runs it, with no reservation ([how to](contribute/cycle_map/README.md)):

```bash
python contribute/cycle_map/task.py --run
```

**Volunteers always search without cuts.** We run the fast searches ourselves; they show where to look, but they prove nothing. What you finish is
proved for good, and nobody has to run it again.

**Open tasks** ([full list with sizes and instructions](contribute/TASKS.md)):

| Task | Pieces | Size of the work |
|---|---|---|
| **[Fill the map](contribute/cycle_map/README.md)** of the full pack at 36 to 52 cards ([which pieces are solved](results/cycle_map/README.md)) | small random tasks | any CPU; minutes to a few hours a task |
| **52 cards, long hands, full search** ([instructions](contribute/BALANCED_52.md)): every cycle in which neither hand ever drops below 18 cards | **4,097 chunks** of 1,024 pieces | any CPU; most pieces take under a second, a few take hours on one thread |
| Complete searches of reduced packs (two or three court ranks) | 101 searches in **13,150 chunks** (about 158,000 GPU-hours) | about 12 GPU-hours per chunk on an RTX 5070 Ti |
| Longer games for the top 100,000 list | open-ended | any machine; one game over 3,354 cards counts |

The searches of reduced packs play every equal deal of the pack: they give the exact count of the infinite deals and the longest finite game.
For the 52-card search and the reduced packs, open an issue to claim a range, or write to
**mikgigs@gmail.com**. The general contributor guide is in [`contribute/README.md`](contribute/README.md).

## Find your way around

| Folder | What you will find |
|---|---|
| [`results/`](results/) | the verified lists of infinite decks, the cycle banks, census results, words and longest games |
| [`code/`](code/) | the search programs and the checkers ([`code/linux/`](code/linux/), [`code/windows/`](code/windows/), [`code/gpu_bmn/`](code/gpu_bmn/)) |
| [`papers/`](papers/) | the PDFs of the three papers |
| [`NEWS.md`](NEWS.md) | news, by date |
| [`docs/`](docs/) | the [glossary](docs/glossary.md), [known counts](docs/known_counts.md), the [map of open sizes](docs/open_sizes_map.md), the [extension draft](docs/extension/EXTENSION_DRAFT.md), the plot script |
| [`contribute/`](contribute/) | how to donate computing power |

## Links

**Other repositories**

*Infinite games*

- [long-mathematics/beggar-my-neighbour-period](https://github.com/long-mathematics/beggar-my-neighbour-period), the shortest cycle and explicit long periodic games
- [Stypox/beggar-my-neighbour](https://github.com/Stypox/beggar-my-neighbour), an evolutionary search for an infinite game in C++ by F. Giovanazzi
- [mscroggs/beggar-my-neighbour](https://github.com/mscroggs/beggar-my-neighbour), a Mastodon bot that posts a never-ending game
- [alessandro-gentilini/pelagaletto2](https://github.com/alessandro-gentilini/pelagaletto2), a simulator of Pelagaletto, a similar Italian game, with notes on its infinite games

*Long games and simulators*

- [matthewmayer/beggarmypython](https://github.com/matthewmayer/beggarmypython), a simulator in Python with the record games, by M. Mayer
- [cybernnal/Beggar-My-Neighbour](https://github.com/cybernnal/Beggar-My-Neighbour), a search for the longest game on graphics cards
- [acinnes/bmn](https://github.com/acinnes/bmn), a search for the longest game in C++ and CUDA, with notes on speed
- [oli-sanders/BeggarMyNeighbour](https://github.com/oli-sanders/BeggarMyNeighbour), a distributed search for the longest games
- [tristan-f-r/beggar-my-neighbour](https://github.com/tristan-f-r/beggar-my-neighbour), the Rust program our fast engine started from

**Dedicated pages**

- [Known historical Beggar-My-Neighbour records](https://www.richardpmann.com/beggar-my-neighbour-records.html), R. Mann
- [stypox.org](https://stypox.org/), the home page of F. Giovanazzi
- [A non-terminating game of Beggar-My-Neighbor](https://arxiv.org/abs/2403.13855) on arXiv
- [The dynamical landscape of Beggar-My-Neighbour](https://arxiv.org/abs/2602.23406) on arXiv
- [Beggar-My-Neighbour on Wikipedia](https://en.wikipedia.org/wiki/Beggar-my-neighbour)

## References

1. **B. Casella, P. M. Anderson, M. Kleber, R. P. Mann, R. Nessler, W. Rucklidge, S. G. Williams, N. Wu**, *A non-terminating
   game of Beggar-My-Neighbor*, The American Mathematical Monthly 132(10) (2025), 978–994,
   [doi:10.1080/00029890.2025.2558484](https://doi.org/10.1080/00029890.2025.2558484); [arXiv:2403.13855](https://arxiv.org/abs/2403.13855).
2. N. Andorno, G. Cernoia, S. Duiz, A. Michelangeli, *The dynamical landscape of Beggar-My-Neighbour: ultra-long matches,
   loops, and infinite matches*, [arXiv:2602.23406](https://arxiv.org/abs/2602.23406), 2026.
3. J. D. Beasley, *The Mathematics of Games*, Oxford University Press, 1989.
4. J. H. Conway, *Re: Impatience*, email to the math-fun mailing list, March 1998, as cited in [1].
5. M. Georgiev, *Infinite games of Beggar-My-Neighbor: searching loops instead of deals*, preprint, Zenodo, 2026,
   [doi:10.5281/zenodo.25635177](https://doi.org/10.5281/zenodo.25635177).
6. M. Georgiev, *A generative grammar for infinite games of Beggar-My-Neighbour: pattern families, skeletons, cycles and
   equal deals*, preprint, Zenodo, 2026, [doi:10.5281/zenodo.25693402](https://doi.org/10.5281/zenodo.25693402).
7. M. Georgiev, *Infinite games of Beggar-My-Neighbour from periodic blocks: a combination theorem*, preprint, Zenodo, 2026,
   [doi:10.5281/zenodo.25693775](https://doi.org/10.5281/zenodo.25693775).
8. S. Ginsburg, E. H. Spanier, *Semigroups, Presburger formulas, and languages*, Pacific Journal of Mathematics 16(2)
   (1966), 285–296, [doi:10.2140/pjm.1966.16.285](https://doi.org/10.2140/pjm.1966.16.285); as cited by C. D. Long (2026).
9. E. L. Lakshtanov, A. I. Aleksenko, *Finiteness in the Beggar-My-Neighbor card game*, Large Systems 49 (2013), 163–166.
10. C. Long, *"Beggar your neighbor" has infinite loops — maybe*, post to rec.puzzles, 1991, as cited in [1].
11. C. Long, *The results of the Beggar Your Neighbor contest*, post to rec.puzzles, 1991, as cited in [1].
12. Long, C. D. (2026). *The unique shortest rank-state cycle in Beggar-My-Neighbour: Six tricks and 38 individual plays*. Hexagon. https://hexagonmath.org/abs/2611.00846v1
13. C. D. Long, *Long periodic games of Beggar-My-Neighbour: balanced deals and protected queue modules*, manuscript, 2026,
   <https://github.com/long-mathematics/beggar-my-neighbour-period/tree/HEAD/long_cycles>.
   A notable example in the same direction as [7]. Our work is independent of it and more general in scope; we became aware of this manuscript in January 2027.
14. R. Mann, *Known historical Beggar-My-Neighbour records*,
   <https://www.richardpmann.com/beggar-my-neighbour-records.html>.
15. M. Mayer, *beggarmypython: Beggar-My-Neighbour simulator in Python, with the record games*,
   <https://github.com/matthewmayer/beggarmypython>.
16. M. M. Paulhus, *Beggar my neighbour*, The American Mathematical Monthly 106 (1999), 162–165,
   [doi:10.2307/2589054](https://doi.org/10.2307/2589054).
17. M. Z. Spivey, *Cycles in War*, Integers 10 (2010), 747–764.

## Citing this work

Please cite the paper whose result you use: paper 2 for the grammar and the census, paper 3 for periodic blocks, and
paper 1 otherwise. For the lists and programs, also give the repository URL. GitHub's *Cite this repository* button
(from [`CITATION.cff`](CITATION.cff)) gives paper 1.

```bibtex
@misc{georgiev2026bmn,
  author    = {Georgiev, Mihail},
  title     = {Infinite games of Beggar-My-Neighbor: searching loops instead of deals},
  year      = {2026},
  publisher = {Zenodo},
  doi       = {10.5281/zenodo.25635177},
  url       = {https://doi.org/10.5281/zenodo.25635177}
}

@misc{georgiev2026bmngrammar,
  author    = {Georgiev, Mihail},
  title     = {A generative grammar for infinite games of Beggar-My-Neighbour: pattern families, skeletons, cycles and equal deals},
  year      = {2026},
  publisher = {Zenodo},
  doi       = {10.5281/zenodo.25693402},
  url       = {https://doi.org/10.5281/zenodo.25693402}
}

@misc{georgiev2026bmnblocks,
  author    = {Georgiev, Mihail},
  title     = {Infinite games of Beggar-My-Neighbour from periodic blocks: a combination theorem},
  year      = {2026},
  publisher = {Zenodo},
  doi       = {10.5281/zenodo.25693775},
  url       = {https://doi.org/10.5281/zenodo.25693775}
}
```

## Licence

- Code: [MIT](LICENSE).
- Data, figures and papers: [CC BY 4.0](LICENSE-DATA.md).

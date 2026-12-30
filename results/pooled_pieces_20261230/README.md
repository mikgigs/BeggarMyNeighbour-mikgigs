# Pieces of all packs in one pool: 165,771 new cycles of the full pack (2026-12-30)

Every known cycle (23,988,302, of 394 sets of courts) was cut at all places where the state of play comes back lap after lap
(splicing theorem, paper 3). Courts that never win a trick are written `*`, so pieces of different packs can be compared.
Pieces with the same states at both ends were then exchanged between cycles.

| Result | Number |
|---|---|
| Swaps of one piece, free courts `*` | 3,155,275, none of them ends |
| New skeletons (all packs, at most 78 cards) | 1,193,287 |
| of these with 16 courts, at most 4 of each fixed rank | 273,968 |
| of these fillable with 4 J, 4 Q, 4 K, 4 A | 42,965 |
| **New cycles of the full pack** | **165,771**, 53 to 78 cards |
| New cycles from swaps with exact ranks | 303, packs with fewer courts, 15 to 67 cards |

- **No new cycle at 52 cards or fewer.** There are 4,375 new skeletons with 16 courts at 52, but none can be filled: they need more high courts than the
  pack has. A second round of swaps, up to 52 cards, gave none either.
- **No new equal deal.** The 10,695 even cycles up to 62 cards were played backwards completely; none is reached. The 74,065 even ones at 64-78
  were rewound later the same day; none is reached either.
- All the new full-pack cycles are cut at constant states.
- Not all rank fillings were listed (at most 3,000 for one skeleton), and only one piece was exchanged at a time.

## How the known cycles are cut
| Kind of cut | Cycles | Share |
|---|---|---|
| ring at `J-` (state `-:-J`), the block theorem | 22,692,700 | 94.6 % |
| other constant states, pieces with the same state | 396,715 | 1.7 % |
| pieces, states that are not all the same | 841,158 | 3.5 % |
| one piece only | 57,729 | 0.2 % |

"Pieces" means at least two cuts that come back in every lap. In the third row the pieces can be exchanged only where another cycle has the same states.

## Checks
- All 165,771 were replayed to an exact repeat by a second program written from the rules (`indep.py`), and each has exactly 4 of every court.
- None is in the three banks; the same lookup found 2,000 of 2,000 known cycles.

## Files
- `new_cycles_full_pack_53_78.txt.gz`: one cycle per line, leader's hand / other hand, top card first.
- `new_cycles_reduced_exact_ranks.txt`: the 303 of packs with fewer courts.
- `new_skeletons.txt.gz`, `interchangeable_pieces.txt.gz` (states before, after, one lap later, period, piece).
- Programs: `code/linux/segments/pooling/`. The cycles are in the banks.

## New cycles by size
| Cards | Cycles |
|---|---|
| 53 | 18 |
| 54 | 78 |
| 55 | 654 |
| 56 | 641 |
| 57 | 1696 |
| 58 | 1268 |
| 59 | 1410 |
| 60 | 1568 |
| 61 | 3576 |
| 62 | 7140 |
| 63 | 8696 |
| 64 | 8808 |
| 65 | 6860 |
| 66 | 5000 |
| 67 | 5851 |
| 68 | 5396 |
| 69 | 10182 |
| 70 | 10349 |
| 71 | 11099 |
| 72 | 9212 |
| 73 | 8693 |
| 74 | 8879 |
| 75 | 9640 |
| 76 | 11182 |
| 77 | 12636 |
| 78 | 15239 |

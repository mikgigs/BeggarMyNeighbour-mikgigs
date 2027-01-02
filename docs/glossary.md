# Glossary: notation, terms and abbreviations

The words used in this repository and in the papers. Read the first two sections and the rest can be looked up when needed.

[Cards and hands](#cards-and-hands) · [Play](#play) · [Packs and deals](#packs-and-deals) · [Infinite games](#infinite-games) · [The grammar](#the-grammar) · [Periodic blocks](#periodic-blocks) · [Searching](#searching) · [Abbreviations](#abbreviations)

## Cards and hands

| Symbol | Card | Penalty |
|:---:|---|:---:|
| `-` | **blank**: any card from 2 to 10; suits and numbers play no role | none |
| `J` | Jack | 1 |
| `Q` | Queen | 2 |
| `K` | King | 3 |
| `A` | Ace | 4 |

- **Court:** a Jack, Queen, King or Ace. **High court:** a Queen, King or Ace.
- **Hand:** the cards of one player, written from top to bottom. The left card is played first.
- **Position `P/Q`:** both hands between two tricks. The player with the hand `P`, before the slash, leads the next trick.
- **Other symbols:** `*` is a court whose rank does not matter. On the maps, `C` is any court. In search programs, `b` is a blank and `c` a court.

## Play

- **Pile:** the cards on the table.
- **Penalty:** the number of cards that a player must pay after a court of the opponent. If a court appears while paying, the payment stops and the opponent has to pay for the new court.
- **Trick:** the play from an empty table until a player takes the pile. This happens when a penalty is paid in full with blanks. The player of the last court puts the pile under their hand, in the order of play, and leads next.
- **Turn:** one card played. Long finite games are measured in turns or in tricks.
- **End of the game:** a player who has to play a card and has none loses.

**Example.** Position `--J-/J-`. The leader plays `-`, the other player plays `J`, and the leader pays one card, `-`. The pile is `-J-`. The other player takes it, holds `--J-` and leads; the opponent holds `J-`. This is the same position with the players exchanged, so this game of six cards never ends.

## Packs and deals

- **Pack** or **deck:** the number of cards and the courts among them. All other cards are blanks.
- **Full pack:** four of each court, 16 courts in all, with any number of blanks. **Standard pack:** the full pack with 52 cards.
- **Reduced pack:** a pack with fewer courts, for example four Jacks only.
- **Pack key:** the courts of a pack in alphabetical order, for example `AAAAJJJJKKKKQQQQ` for the full pack.
- **Equal deal** or **balanced deal:** both players get the same number of cards, as in a real game. It needs an even number of cards.
- **Infinite deal:** an equal deal whose game never ends.

## Infinite games

- **Cycle:** a sequence of positions that returns to its beginning. Every infinite game ends up in a cycle. A cycle counts once, whichever of its positions is written down.
- **Length** or **period:** the number of tricks until the same position returns.
- **Transient:** the tricks from the deal until the game enters the cycle.
- **Reached:** a cycle is reached if at least one equal deal leads into it. Some cycles are not.
- **Rewind:** play a cycle backwards, to find every deal that leads into it.
- **Smallest hand:** the smallest number of cards that a player holds on a cycle, counted between tricks. Often it is the two cards `J-`.
- **Start position:** the one position chosen to name a cycle. It is taken where a hand is smallest.
- **Cycle bank:** the list of all known cycles, in three parts: the main bank, the bridge bank (packs close to the full pack) and the generated bank.

## The grammar

The grammar describes cycles by their form ([explanation](explained/grammar.md), paper 2).

- **Free court:** a court on a cycle whose penalty is never paid in full. It never wins a trick, so its rank can often be changed without any effect. All others are **working courts**.
- **Skeleton:** a cycle with every free court replaced by `*`.
- **Pattern:** a skeleton without its blanks, so only the order of the courts.
- **Gaps:** the numbers of blanks between the courts. Pattern and gaps together give the skeleton.
- **Frame:** a pattern with two open places, the **slots**, which are filled with short words. 33 frames give all 190 known patterns of the full pack at even sizes from 24 to 52 cards.
- **Jack-only:** a cycle on which only Jacks win tricks.

## Periodic blocks

The theory of periodic blocks explains cycles as chains of independent parts ([explanation](explained/rings.md), paper 3).

- **Word:** any row of cards, for example `--J`.
- **Long hand, short hand:** the two hands when one of them is small, mostly `J-`.
- **Lap:** the play from one position with the short hand `J-` to the next one with the same player holding it.
- **Block:** a part of the long hand that is played in whole laps, whatever follows it. The cards won in these laps form its **image**.
- **Periodic block:** a block that becomes itself again after one or more such steps. `--J` is the simplest: it is its own image.
- **Irreducible block:** a periodic block that is not made of shorter ones.
- **Ring:** a cycle seen as a closed chain of periodic blocks. Blocks can be exchanged and combined freely.
- **Peak:** the largest size that the short hand reaches while a block is played.
- **Swap game:** a cycle on which the players take turns in holding the short hand, for example `J--J-`. It is not a chain of blocks.

## Searching

- **Census:** a search through all possible start positions of a pack.
- **Piece:** one numbered part of a census. Every cycle belongs to exactly one piece. **Subpiece:** a part of a piece.
- **Class:** pieces sorted by the smallest hand: **S** (small) 2 cards, **M** (medium) 3 to 17 cards, **B** (balanced, long hands) 18 or more.
- **Full search**, also *uncut* or *exhaustive*: nothing is left out. A piece searched in this way is **solved**, and a deck is solved when all its pieces are.
- **Quick search**, also *fast census*: it follows rules learned from known cycles. It is thousands of times faster but can miss cycles, so it proves nothing.
- **Cut** or **rule:** a condition under which a search stops early. A *proved* cut loses nothing. A *learned* cut only holds for the cycles known so far.
- **Promising piece:** a piece that contains known cycles, lies next to one that does, or has cycles at the same place in another deck.
- **Light and heavy pieces:** pieces that need little or much work.
- **Positions:** the unit of work, the number of game states that a search visits.
- **Card-year:** the work of one graphics card in one year. Here *card* means the graphics card, not a playing card.

## Abbreviations

| Short | Meaning |
|---|---|
| BMN | Beggar-My-Neighbour |
| A, K, Q, J | Ace, King, Queen, Jack |
| S, M, B | classes of pieces by smallest hand: 2, 3 to 17, 18 or more cards |
| n | number of cards in the pack |
| m0 | number of cards in the smallest hand of a cycle |
| J0 | a Jack that is answered at once by another court, so nothing is paid for it |
| nj0 | in folder names: a census that uses neither the learned rule about J0 nor any other learned rule |
| m3 | in folder names: smallest hand of 3 or more cards |
| c3 | in folder names: pack with three of each court |
| key | the start position that names a cycle in the lists |
| reach `yes`, `no`, `unknown` | in the lists: an equal deal leads into the cycle; none does; not yet examined |
| `odd` | in the same column: odd number of cards, so there is no equal deal |
| CPU, GPU | processor, graphics card |
| DOI | permanent link to a published paper |

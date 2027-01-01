# The ring theory: how infinite games are built

*The full theory, with proofs, is in [paper 3](../../papers/Georgiev_BMN_periodic_blocks_preprint.pdf).*

## The rules in one minute

Two players hold their cards face down and take turns to play the top card onto a pile. Most cards are **blanks** and ask for nothing. Jack, Queen, King and Ace ask the other player to **pay** 1, 2, 3 or 4 cards.

- If the payment is all blanks, the player who asked takes the whole pile, puts it **under** their hand, and starts again.
- If one of the payment cards is itself a Jack, Queen, King or Ace, the payment stops, and now the *other* player has to pay.
- A player who has to play but has no cards left loses.

Nobody ever makes a choice. We write a blank as `-` and a hand from top to bottom, so `--J-` means blank, blank, Jack, blank.

## Try it: six cards that never end

Give one player `--J-` and the other `J-`. The first player starts.

1. The first player plays a blank, the second plays the Jack, and the first pays one blank.
2. The second player takes those three cards. Now the second player has `--J-`, the first has `J-`, and the second starts.

The two players have simply changed places. Two more minutes will not help, and neither will two more years: this game never ends.

## The tape recorder

Now give one player a long hand and leave the other with `J-`. Think of an old tape recorder:

- **The long hand is the tape.** It is read from the front, card by card.
- **The short hand is the recording head.** It takes in a few cards, works on them, and is soon back to `J-`.
- **The piles that the long hand wins are recorded at the end of the tape.**

So the tape moves past the head, and what was read at the front appears again at the back. If the tape ever comes back to how it was, it plays forever: a closed loop of tape. That is why we speak of **rings**.

## Songs on the tape

Here is the main discovery. The tape can be cut into pieces, like songs, and the head treats every song separately. It reads one song, records it again at the end, and has forgotten it completely when the next one starts.

![Three songs on the tape](tape.png)

*A real game with 20 cards. Each colour is one song. In every step the head reads the first song and records it at the end, just before the last blank.*

Look at each colour on its way through the picture:

- **Blue** is recorded exactly as it was.
- **Orange** comes back with its King and Ace exchanged. The next time they are exchanged back.
- **Green** comes back with its King in another place. The next time the King returns.

A song that comes back to itself after one or more recordings is called a **periodic block**. After six steps all three songs are as they were, and in the same order. The game has returned to its start and repeats forever.

## Any songs, in any order

Because the head forgets each song before it reads the next, the songs cannot disturb each other. So:

> **Put any periodic songs on the tape, in any order and as many as you like, and one blank at the end. Against a hand `J-` the game never ends.**

This is the *combination theorem* of paper 3, and it is proved. In the example, all six orders of the three songs give an infinite game. Add a fourth song, and you get a longer one.

How long is the loop? It is like wheels of different sizes on one machine: a song that returns after 2 recordings and one that returns after 3 are both back after 6.

## What it explains

- **Infinite games are built, not only found.** To find new ones we look for new songs, which are short, instead of whole games, which are long.
- **The standard pack is full of them.** For 52 cards with four Jacks, Queens, Kings and Aces, 625,686 of the known loops are exactly three songs followed by a blank, each song with one Jack. 14 more are made of two songs, one of them with two Jacks.
- **There is no largest loop.** Two formulas in the paper give infinitely many songs, and infinite games for every choice of two or more court cards.

![The size of one hand along two loops](hand_sizes.png)

*The number of cards in one hand. On the left, the hand is down to `J-` at every orange dot: the head is free for the next part of the tape. On the right, the shortest loop of the standard pack: both hands stay long, so it is not made in this way.*

## The head can be something else

The short hand does not have to be `J-`. A tape can be cut wherever the head is in the same state again and again. Pieces cut in this way can also be joined, and they gave many new loops.

![Known loops by number of cards](loops_by_size.png)

*Known loops by the size of the pack. "Full pack" means four Jacks, Queens, Kings and Aces, with any number of blanks. The counts show what has been found, not everything that exists.*

## What it does not explain

- Some loops, like the one on the right above, are not made of such songs.
- The theorem gives **loops**. It does not say whether a fair deal, with the same number of cards for both players, ever runs into a given loop. That is checked separately, by playing backwards.

## Check it yourself

```bash
python docs/explained/play.py "--J-/J-"
python docs/explained/play.py "--J--A-K-J--K---J-/J-"
```

The program plays any hand you type and tells you whether the game ends or repeats.

**Next:** [the grammar of infinite games](grammar.md) · [back to the main page](../../README.md)

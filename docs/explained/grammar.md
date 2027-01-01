# The grammar of infinite games, explained simply

*No mathematics needed. The exact version is in [paper 2](../../papers/Georgiev_BMN_generative_grammar_preprint.pdf).*

## The idea

We know more than a hundred million deals of Beggar-My-Neighbour that never end. Are they all different, like grains of sand? Or are they made by a few rules, like the sentences of a language?

They are like sentences. A language has countless sentences, but few sentence forms: take *"The ___ chased the ___"*, fill the gaps, and you get as many sentences as you like. The infinite games work in the same way, and the rules that build them are what we call their **grammar**.

(New to the game? The rules take one minute: see [the page on rings](rings.md#the-rules-in-one-minute). We write a blank card as `-`, and `/` stands between the two hands.)

## First, the roundabout

An infinite game always ends up going round in circles: after some time a position comes back, and from there everything repeats. Think of a roundabout:

- The **loop** is the roundabout itself.
- A **deal** is a place somewhere in the town. If its road leads to the roundabout, the game drives in and never comes out.

Many roads lead to the same roundabout. So it is better to study the roundabouts than every road in town.

## Five levels, from a form to a game

![The five levels](levels.png)

*The first infinite game of the standard pack, found by Casella et al., at all five levels. `*` is a wildcard.*

Read it from top to bottom, as if you were writing a sentence:

1. **Frame: the sentence form.** The order of the important cards, with two gaps.
2. **Pattern: the gaps are filled.** Here the words `AKAAJ` and `J` go in. Other words give other patterns.
3. **Skeleton: the spaces.** Now the blank cards are placed between the others. Only a few ways of placing them work.
4. **Loop: the names.** The wildcards `*` become real cards.
5. **Deals: the roads.** We play the loop *backwards* to find every deal that leads into it. Here there are 30 with 26 cards for each player. This is one of them:

```
-----------Q----KQ-K-J----/---K---A-KQQJ-A----AAJ--J-
```

After four tricks it is in the loop, and the loop repeats every 62 tricks.

## The cards that nobody ever finishes paying

Why are there wildcards? A Queen asks for 2 cards and an Ace asks for 4. But sometimes the payment is always interrupted early, because another Jack, Queen, King or Ace turns up first. Then nobody finds out how much the card was asking for.

It is like a shop where you are always called away before you reach the till: the price on the label makes no difference.

Such a card can be exchanged for another one without changing the game. In the loop above, the Ace and the Queen in the two wildcard places can change places, and the game goes on in the same way. This is proved, and it is why one skeleton gives many loops at once.

## How much the grammar saves

![From deals to frames](../readme/hierarchy.png)

*The full pack (four Jacks, Queens, Kings and Aces) with 24 to 52 cards.*

Almost 133 million infinite deals lead into 4.9 million loops. These come from 9,165 skeletons, 179 patterns and just **32 frames**.

## Where infinite deals are found

![Infinite deals by pack size](deals_by_pack.png)

*Known infinite deals with equal hands. From top to bottom: packs with one, two, three and four each of Jack, Queen, King and Ace. Solid bars are complete counts; hatched bars show what is known so far. Each step on the scale is ten times more.*

## What is proved, and what is not

- **Proved:** every listed deal never ends; a card that is never fully paid can be exchanged; all loops are known for full packs of every even size up to 34 cards.
- **Observed:** most patterns fit a frame with two gaps, but not all of them. The shortest loop of the standard pack, for example, does not.
- **Open:** nobody knows yet whether there are more loops with 36 to 52 cards. [You can help to find out](../../contribute/cycle_map/README.md).

## Check it yourself

```bash
python docs/explained/play.py "-----------Q----KQ-K-J----/---K---A-KQQJ-A----AAJ--J-"
```

**Next:** [how infinite games are built: the ring theory, explained simply](rings.md) · [back to the main page](../../README.md)

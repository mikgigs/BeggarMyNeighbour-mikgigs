# Forbidden words

Some short sequences of cards never turn up in the infinite games of the full pack (four Jacks, Queens, Kings and Aces). In ordinary games they are everywhere. We call them **forbidden words**, and there are **308** of them.

This is an observation and not a proof. It holds for all 11,583,691 infinite cycles of the full pack that we know, with 24 to 78 cards, **without an exception so far**. Only a part is proved: 89 of the words are impossible in one large class of infinite games, those built from [blocks](explained/rings.md) with a single Jack each.

## How to read a word

| Sign | Card |
|:---:|---|
| `-` | a blank (2 to 10) |
| `J` | a Jack |
| `c` | a Queen, a King or an Ace |

So `JJJ` is three Jacks in a row, and `Jc---` is a Jack, then a Queen, King or Ace, then three blanks.

**Where to look.** After every trick the winner puts the pile under their hand. Look at the place where the two parts meet: the last seven cards of the old hand and the first seven cards of the pile.

```
   old hand                  pile
   . . . - - J - -     J c - - - ...
             last 7  |  first 7
```

In an infinite game of the full pack, none of the 308 words ever appears there, after any trick. In random deals of the standard 52-card pack, **52 % of all tricks** produce one; with 36 cards it is 73 %.

## The ten strongest words

A search for infinite games can stop as soon as a forbidden word appears. This table shows how much of the complete search at 52 cards lies behind each word (an estimate, for smallest hands of 3 to 17 cards). The shares overlap, so they do not add up. All 308 words together cut about 99 %.

| Word | Share of the search behind it | Cycles of other packs that contain it |
|---|---:|---:|
| `Jc---` | 33 % | 156 |
| `--Jc--` | 21 % | 150 |
| `---Jc-` | 19 % | 133 |
| `cJ-c` | 19 % | 19 |
| `J-cc` | 18 % | 223 |
| `J-J-` | 17 % | 377 |
| `Jcc--` | 12 % | 11 |
| `J---c---` | 12 % | 130 |
| `cc----c-` | 11 % | 33 |
| `--cJc` | 11 % | 6 |

## Is it a law?

**No, not for every pack.** Packs with other numbers of courts have infinite games too, and among 14.8 million known cycles of such packs, 1,238, or about one in 12,000, contain a forbidden word. A very small one is easy to play through:

```
---JJ-/JJ-
```

So 170 of the 308 words do occur somewhere, only never in the full pack. The other **138 words occur in no infinite game we know, with any pack.** Is there a reason? That is open. A proof, even for a few of them, would make the complete search of the open decks faster: these 138 words alone would cut about 42 % of it at 52 cards.

**It is not the number of courts.** One might guess that too many courts close together always end a game. They do not: on 1,040 cycles of the full pack six courts in a row stand where hand and pile meet, for example on this one with 24 cards:

```
-AJQ--A-AQ-AJQ--/KKKJKQJ-
```

Six courts without a Jack, `cccccc`, never occur there. So the order of the cards matters, and not only how many courts there are. We checked this on all 26,410,980 cycles we know.

We use the full list only for the [quick search](../results/cycle_map/README.md), which proves nothing by itself. The complete search never uses it.

## Words found in no infinite game at all

**4 cards (1):** `JcJc`

**5 cards (7):** `J-Jcc` `JcccJ` `Jcccc` `c-Jcc` `cJc-c` `cJccc` `ccJc-`

**6 cards (17):** `-ccccc` `J--ccJ` `J-c-JJ` `Jc--cJ` `Jc-ccc` `Jcc-cJ` `Jcc-cc` `Jccc--` `Jccc-J` `c--JcJ` `cc--JJ` `cc--Jc` `ccc--c` `cccc-c` `ccccJc` `ccccc-` `cccccc`

**7 cards (47):** `---cccJ` `--Jc-cJ` `--Jc-cc` `--c-ccJ` `-c-c-JJ` `-cJ--cc` `-cc-ccJ` `-ccc-cJ` `J--cccc` `J-c-J-c` `J-c-ccJ` `J-c-ccc` `Jc--c-J` `Jc-c-JJ` `Jc-c-cJ` `Jc-c-cc` `Jc-cc-J` `Jc-cc-c` `JcJ--cc` `Jcc-c--` `Jcc-c-J` `Jcc-c-c` `Jccc-c-` `Jccc-cJ` `Jccc-cc` `c---JcJ` `c--c-Jc` `c--c-cJ` `c--cccc` `c-c--Jc` `c-c--cJ` `c-c-ccc` `c-cc-cc` `c-cccJc` `c-ccccJ` `cJ--cc-` `cc-c-JJ` `cc-c-cJ` `cc-cc-J` `cc-cc-c` `cc-cccJ` `cc-cccc` `ccc-J-c` `ccc-c-J` `ccc-cc-` `ccc-ccJ` `cccc-Jc`

**8 cards (66):** `---ccc-J` `--ccc-J-` `-ccJ--cc` `J---cc-J` `J--c-J-c` `J--cc--J` `J--cc--c` `J--ccc-c` `J--cccJ-` `J-c-J--J` `J-c-cc-J` `J-c-cc-c` `JJ--c-cJ` `JJ--c-cc` `Jc--c-c-` `Jc-c--c-` `Jc-c--cc` `Jc-c-c--` `Jc-c-c-J` `Jc-c-c-c` `Jc-cJ--J` `Jc-cJ--c` `Jc-cc--c` `JcJ--c--` `JcJ--c-J` `c---Jccc` `c--c--cJ` `c--ccc-J` `c--ccc-c` `c--cccJ-` `c--cccJc` `c-J-c--J` `c-J-c-cc` `c-c--c-J` `c-c--ccc` `c-c-c-J-` `c-c-c-c-` `c-c-c-cc` `c-c-cc--` `c-c-cc-J` `c-c-cc-c` `c-cc-c--` `c-cc-c-c` `c-cc-cJ-` `c-ccc-J-` `c-ccc-Jc` `c-ccc-c-` `c-ccc-cc` `c-cccc--` `c-cccc-J` `cc----Jc` `cc---ccJ` `cc--c-cc` `cc-J-c-c` `cc-c-c--` `cc-c-c-J` `cc-c-c-c` `cc-c-cc-` `cc-cc--c` `ccJ--J-J` `ccc---Jc` `ccc---cc` `ccc-c-c-` `ccc-c-cc` `cccJ--cc` `cccc--J-`

## Words found only in other packs

Each example is a cycle that contains the word. The first hand leads.

| Word | Cycles | Example |
|---|---:|---|
| `JJc` | 40 | `----J-JJ-/Q-JA-Q--` |
| `JJJ` | 11 | `------J-/JJJ-` |
| `cJJ` | 8 | `-----J-K-KJ-J-/---K-KJ-` |
| `J-J-` | 377 | `------J-/-JJ-` |
| `J-cc` | 223 | `-J---Q-QJ-/-KK---` |
| `J-cJ` | 30 | `A-A----JJ-/JJ-` |
| `cJ-c` | 19 | `-J---Q-QJ-/-KK---` |
| `J-JJ` | 14 | `---JJ-/JJ-` |
| `JJ-J` | 14 | `--JJ-J-/A-J-` |
| `Jc-J` | 14 | `----J-JJ-/Q-JA-Q--` |
| `cJ-J` | 9 | `-------AJJA-J-/-JAA----` |
| `cJcJ` | 3 | `----A--QJ-/AJQJ------AQ--` |
| `JJ-c` | 2 | `----------------------J-J---K---/--J----K--K---` |
| `JccJ` | 1 | `-----------------J-J--J-/-Q-J----Q-QQ--` |
| `c-J-J` | 217 | `--A-A-A-A-QJ-/JK--K-J--KJ-` |
| `J--cJ` | 211 | `--A-A-A-A-QJ-/JK--K-J--KJ-` |
| `Jc---` | 156 | `-J---Q-QJ-/-KK---` |
| `J---J` | 148 | `------J-/-JJ-` |
| `JJ---` | 86 | `-----J-K-KJ-J-/---K-KJ-` |
| `J--Jc` | 48 | `-----Q-J--JQ--/JQ--` |
| `J--JJ` | 20 | `--JJ-J-/A-J-` |
| `Jc--J` | 14 | `-------AJJA-J-/-JAA----` |
| `Jcc--` | 11 | `----J-JJ-/Q-JA-Q--` |
| `JJ--J` | 9 | `----------------A-JJ-/JJ-` |
| `--cJc` | 6 | `---------J---KK-Q--/----J---Q--` |
| `J-JcJ` | 4 | `---A--K-J-JAJ-/-K--K----J-` |
| `c-cJc` | 3 | `-----J-K-KJ-J-/---K-KJ-` |
| `-ccJc` | 2 | `------KAJA-A-K--K---/---J----J-` |
| `c-JcJ` | 2 | `------AQ-JA--Q-A----/AQ-JJQ--J-` |
| `cc-JJ` | 2 | `------AQ-JA--Q-A----/AQ-JJQ--J-` |
| `-cJcc` | 1 | `--------JK---J-/--A-AK---J--AK---` |
| `Jcc-J` | 1 | `----------K-J--Q--J------------K---/K---Q--------Q-J-` |
| `cJcc-` | 1 | `--------JK---J-/--A-AK---J--AK---` |
| `J--J-c` | 230 | `-----K-J-/JK-K-J-` |
| `--c-JJ` | 212 | `--------Q---QJ-/JJ--QQ-J-` |
| `--Jc--` | 150 | `-J---Q-QJ-/-KK---` |
| `---Jc-` | 133 | `-J---Q-QJ-/-KK---` |
| `c---JJ` | 20 | `J-JJ-/JK-K---` |
| `J-c--c` | 18 | `---------J--JJ-/A--AJ-` |
| `J-c-c-` | 17 | `--------Q---QJ-/JJ--QQ-J-` |
| `cJ---c` | 12 | `--------QJ---Q--/--JQ--J-` |
| `JcJ---` | 11 | `----A--QJ-/AJQJ------AQ--` |
| `c--J-J` | 9 | `------------Q--J-J-/-JJ-` |
| `J---cJ` | 7 | `-----JA----J-/-JJ-` |
| `J-Jc--` | 7 | `--------Q--J-/J-QQQ-------JJ-` |
| `c--J-c` | 6 | `----JK-Q--J-/KQ-QJ-` |
| `-cc-Jc` | 4 | `--J--KQ-JQ--/K-K---JJ-` |
| `c-Jc-c` | 4 | `-----K-J-/JK-K-J-` |
| `J-c-Jc` | 2 | `----J-JJ-/Q-JA-Q--` |
| `Jc--cc` | 2 | `---------J---KK-Q--/----J---Q--` |
| `c--Jcc` | 2 | `----J-JJ-/Q-JA-Q--` |
| `cc-Jc-` | 2 | `--J--KQ-JQ--/K-K---JJ-` |
| `JJ--cc` | 1 | `--------Q---QJ-/JJ--QQ-J-` |
| `Jc-ccJ` | 1 | `-----JA-AQJ--J-/-AA-J-` |
| `JcJ--J` | 1 | `-------------K----Q---K---/-J-----QJ---QK--J-` |
| `c-c-Jc` | 1 | `------AQ-JA--Q-A----/AQ-JJQ--J-` |
| `-c-c-cJ` | 205 | `--A-A-A-A-QJ-/JK--K-J--KJ-` |
| `----J-J` | 144 | `------J-/-JJ-` |
| `---JJ--` | 64 | `----------------JJ-/J--J-` |
| `--J--cc` | 49 | `-------K-JQ--/QK-J-` |
| `J--cc-J` | 38 | `-------K-JQ--/QK-J-` |
| `-cc--cJ` | 21 | `------J-/JA--JA-A--Q--J-` |
| `c----JJ` | 20 | `A-A----JJ-/JJ-` |
| `cc--c-J` | 20 | `--------J--Q--QA--A-J-/--Q--` |
| `J----Jc` | 19 | `----JK-Q--J-/KQ-QJ-` |
| `-c---cJ` | 16 | `----A--QJ-/AJQJ------AQ--` |
| `J----cc` | 16 | `----J--A--A-JJ-/AJ-` |
| `c----cJ` | 16 | `---------J-KK---/-KJJ--K-J-` |
| `c--c--J` | 15 | `-----JA-A--QJ--J-/-AA-J-` |
| `--Jc-c-` | 13 | `-------AJJA-J-/-JAA----` |
| `--c--Jc` | 12 | `----J-JJ-/Q-JA-Q--` |
| `J---c-c` | 12 | `-J---Q-QJ-/-KK---` |
| `JJ--c--` | 10 | `---------A-AJ-/-JJ--A----` |
| `J----cJ` | 9 | `-----JJ----QJ-/KQ-J-` |
| `c---c-J` | 9 | `--J--KQ-JQ--/K-K---JJ-` |
| `J-c--J-` | 8 | `-----JJ----QJ-/KQ-J-` |
| `J--c--J` | 7 | `--------------J-J-/-JK--J-` |
| `J-c---c` | 7 | `-------------J-K---/-K-J-` |
| `cc---cJ` | 7 | `----------J--K---KA---AJ-/--K---` |
| `--cc-cJ` | 6 | `----JK-Q--J-/KQ-QJ-` |
| `J----JJ` | 6 | `---------JJ-/---JJ-` |
| `J---c-J` | 6 | `--J-/JJ---A-J-` |
| `Jc--c--` | 6 | `--A-K-J-/---JQ-Q-J-----J-Q--` |
| `c-c-ccJ` | 6 | `--A-Q-K-J--K-K-A-J-/Q-K---A-K-QQJ--J-` |
| `-cc-c-J` | 5 | `----JK-Q--J-/KQ-Q-J-` |
| `c--cc-c` | 5 | `--------JQ-A----J-/-Q--QA-AJ-` |
| `---c-Jc` | 4 | `-------J--K-QA-Q--/-------JAK---` |
| `--c--JJ` | 3 | `---------A-AJ-/-JJ--A----` |
| `J--cc-c` | 3 | `------KAJA-A-K--K---/---J----J-` |
| `c-cc--J` | 3 | `------J-/JA--JA-AQ--J-` |
| `JJ--c-J` | 2 | `---------J-KK---/-KJJ--K-J-` |
| `cc-c--J` | 2 | `--------JQ-A----J-/-Q--QA-A--J-` |
| `cc-c--c` | 2 | `-------J--K-QA-Q--/-------JAK---` |
| `-cc-cc-` | 1 | `---------J-KJ-/QJ----KQ--Q-K---` |
| `-cc-ccc` | 1 | `-----AQ--Q--/AA-AQQ--` |
| `-ccc--J` | 1 | `-----------------------AAQ--/--------J---J--QQA--J-` |
| `J---ccJ` | 1 | `-------------------------KAK------A----/---------J-J-` |
| `J---ccc` | 1 | `-----------QJ---AAA-Q----------J-/Q------J-` |
| `c-J-c-J` | 1 | `-------------------A----------QQ--/A----K-J-K-J-` |
| `c-c--JJ` | 1 | `J-JJ-/JQ-Q--` |
| `c-c-J-c` | 1 | `-------J--K-QA-Q--/-------JAK---` |
| `cc--ccc` | 1 | `----------Q--QA----/--A----QA--A----Q--` |
| `cc-ccc-` | 1 | `-----AQ--Q--/AA-AQQ--` |
| `cJ--c--c` | 268 | `---A-AQ--/AJ--A--KJ-` |
| `J--c--cJ` | 264 | `---A-AQ--/AJ--A--KJ-` |
| `J-----cc` | 161 | `-----------Q-AJ-/KAQ-KJ-` |
| `J---c---` | 130 | `---A----J-/--JAA----` |
| `---J---c` | 124 | `-----JA----J-/-JJ-` |
| `-c--cc--` | 112 | `-J---Q-QJ-/-KK---` |
| `J--c--cc` | 104 | `--------J--Q--QA--AJ-/--Q--` |
| `c--cc--c` | 104 | `--------J--Q--QA--AJ-/--Q--` |
| `---c--J-` | 74 | `---Q--J-/--JQQ--` |
| `----c-J-` | 60 | `-----Q-J--JQ--/JQ--` |
| `------Jc` | 53 | `---Q--J-/--JQQ--` |
| `cc----c-` | 33 | `-J---Q-QJ-/-KK---` |
| `cJ-----J` | 32 | `------------Q--J-J-/-JJ-` |
| `------JJ` | 31 | `-----JA----J-/-JJ-` |
| `--cc-J-c` | 31 | `--A-JA--J-/J-A-----J-` |
| `------cJ` | 27 | `------------Q--J-J-/-JJ-` |
| `c----c-J` | 25 | `--A-JK--J-/J-K----A-J-` |
| `J-----Jc` | 15 | `-----JA----J-/-JJ-` |
| `J-c----J` | 15 | `-----K-J-/JK-K-J-` |
| `c---c--J` | 15 | `-----JA-A---QJ--J-/-AA-J-` |
| `c-----cJ` | 14 | `--------------A-J-/-----A-J-------A--J-` |
| `-J-c---J` | 13 | `-----J--JJQ-Q--/-JQ-Q--` |
| `J-----JJ` | 13 | `-----------JJ-/----JJ-` |
| `J----c-c` | 12 | `---A--K-J-JAJ-/-K--K----J-` |
| `---c-J-c` | 11 | `----J--A--A-JJ-/AJ-` |
| `Jc-c----` | 10 | `------J-/-J--Q-JQ-Q--` |
| `c--c--c-` | 10 | `--------Q-A--KA--K-J-/Q----J-` |
| `J---c--J` | 9 | `------------J-QJ-/J--J-` |
| `J---cc--` | 9 | `------J-/-J--Q-JQ-Q--` |
| `c--J---c` | 9 | `----J--A--A-JJ-/AJ-` |
| `--J---cc` | 8 | `---------J---KK-Q--/----J---Q--` |
| `-c-J-c--` | 8 | `-----K-J-K--KJ----J-/-K--J-` |
| `-c-c-c--` | 8 | `-----Q----Q-QJ-/KA-Q-KJ-` |
| `c-c--c--` | 8 | `---------J-KJ-/QJ----KQ--Q-K---` |
| `-c-c--J-` | 7 | `-----JA-A-QJ--J-/-AA-J-` |
| `c--c-c--` | 7 | `-----------QQ--/Q-Q--` |
| `-c-J---c` | 6 | `----J--A--A-JJ-/AJ-` |
| `J----c-J` | 6 | `----------------A-JJ-/JJ-` |
| `c-J---c-` | 5 | `----J--A--A-JJ-/AJ-` |
| `J-c---Jc` | 4 | `-----J--JJQ-Q--/-JQ-Q--` |
| `c-----JJ` | 4 | `-------AJJA-J-/-JAA----` |
| `cc---J-c` | 4 | `----J--A--A-JJ-/AJ-` |
| `J--ccc--` | 3 | `---------------A----------QA----J-/Q-JQ---A--J-` |
| `c-c-c--J` | 3 | `------J-/JA--JA-A-Q--J-` |
| `cc--cc--` | 3 | `------Q---AQ--/--KA------K---` |
| `-----ccJ` | 2 | `------KAJA-A-K--K---/---J----J-` |
| `----cccc` | 2 | `--------AA----Q--A-----Q--/-----Q------Q--A----` |
| `--J-c-cJ` | 2 | `-----J-K-KJ-J-/---K-KJ-` |
| `-c--c-J-` | 2 | `-----------------J-J--J-/-Q-J----Q-QQ--` |
| `J-c-J---` | 2 | `-----JJ----QJ-/KQ-J-` |
| `Jc-c---c` | 2 | `----J-JJ-/Q-JA-Q--` |
| `Jc-c--J-` | 2 | `----JK-Q--J-/KQ-QJ-` |
| `c--c-c-J` | 2 | `--------Q---QJ-/JJ--QQ-J-` |
| `c--ccc--` | 2 | `---------Q--AQA----/Q-QA----A----` |
| `cc---cc-` | 2 | `-------A--Q-A----QQ--/K-KA---K---` |
| `-J--c-Jc` | 1 | `------J-/-J--Q-JQ-Q--` |
| `-ccc-c--` | 1 | `------A---A--Q-Q--/-------KK--QKA----` |
| `J--c-ccc` | 1 | `----J--K-KAA-K---/-----J-A-----J-` |
| `Jc-c---J` | 1 | `-----J--JJQ-Q--/-JQ-Q--` |
| `c--cc--J` | 1 | `------------------J--A-Q--/-K-----A-K-----J-----Q--` |
| `c-c---Jc` | 1 | `------------------J--A-Q--/-K-----A-K-----J-----Q--` |
| `c-c---cc` | 1 | `------A---A--Q-Q--/-------KK--QKA----` |
| `c-c--c-c` | 1 | `-------J--K-QA-Q--/-------JAK---` |
| `c-cc--c-` | 1 | `---------Q----JK-----Q-KQ--K---/---J-J-` |
| `cc--c--c` | 1 | `------------------K--K-Q--/---K-Q-Q--KQ--` |
| `cc--c-c-` | 1 | `---------J-KJ-/QJ----KQ--Q-K---` |
| `ccc----c` | 1 | `---------Q--AQA----/Q-QA----A----` |

## Find an exception!

One infinite game of the full pack with a forbidden word would be a real discovery. If you find a cycle of the full pack, check it against the list: [`words.tsv`](../results/forbidden_words/words.tsv) has all words with their numbers, and [`handwords_test.c`](../code/linux/census_lazy/balanced/patterns/handwords_test.c) collects the words from a list of cycles.

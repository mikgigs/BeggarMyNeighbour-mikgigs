# Joining known cycles where their states agree

Paper 3 proves that two cycles can be joined at a cut of one hand where the whole sequence of states agrees, lap after lap (splicing theorem; state = the other
hand and the pile). `splice.cpp` cuts cycles in this way, collects the pieces, and walks through all ways to join them to a full pack of at most 69 cards.
`pk.cpp` plays the joined positions.

Source: all 990,964 known cycles (full pack and packs with fewer courts) whose smallest hand has at least 3 cards and that have fewer than 400 tricks.

| | |
|---|---|
| different cuts | 42,047,279 |
| cuts where the walk has a choice | 5,280,561 |
| joined positions played | 8,790,900 |
| of these, games that end | **0** |
| different full-pack cycles | 78,130 |
| of these, new | **658** |

The new ones have 57 to 64 and 67 to 69 cards, 19 or more tricks, and a smallest hand of 3 cards (`new_cycles.txt`: cards, cycle, tricks). The 220 with an even
size were played backwards completely: no equal deal leads to them. The pieces of packs with fewer courts give no further full-pack cycle.
The walk was limited to 3,000 positions for each start; 6 starts reached a limit.

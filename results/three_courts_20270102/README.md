# Three courts: series of sizes with an infinite game

**Series.** Take a cycle and add blanks to its runs in a fixed proportion v. The course of play stays the same for every t = 0, 1, 2, ... if each decision of the play (who reaches a court first, whether a penalty is paid) has the form a + bt >= 0 with a, b >= 0, or a + bt < 0 with a < 0, b <= 0. `cover.py` plays the cycle with runs of the form a + bt, checks every decision and the return. So one finite check proves an infinite game for all sizes n0 + tD.

**Jack, Queen, King.** 797 series (`series_JQK.tsv`) prove an infinite game at every size from 43 to 2,633 cards, and for 99.9 % of the sizes up to two million. Not covered above 42: 2634, 4164, 4334, 5314, ... Nothing is known about these. Without an infinite game, by complete search: 5-13, 17-19, 22, 24, 27, 29, 42.

**Density.** Modulo M = 1,954,998,045 the series whose step divides M leave 6,191,816 remainders open (`close.py`). So for J, Q, K the sizes with an infinite game have a lower density of at least 99.68 %.

**No finite list found.** All open sizes leave the remainder 2 or 4 modulo 5 and one of 6 remainders modulo 45. But with more steps the number of open remainders grows (2, 6, 28, 196, 1,692, 10,688, 199,736, 6,191,816 for M = 5, 45, 585, ...) while their share falls. So these series do not add up to a proof for all sizes, and a different argument is needed.

**Two Jacks and a Queen.** 373 series (`series_JJQ.tsv`); 39,564 sizes up to one million are not covered. By complete search up to 154 cards there is no infinite game only at 5-7, 9, 10, 12, 13, 18 and 43.

**Open.** Is there an infinite game at every size from 43 cards on for J, Q, K?

**Check.** `verify.cpp` is another program and plays the games card by card at t = 0, 1, 2 and 7, as far as they have at most 400,000 cards: all 1,170 series of both lists right. `check_symbolic.py` checks every decision of all 1,170 series again with separate code, and `complete_small.cpp` repeats the complete search of the small packs. `short.cpp` lists the cycles, `cov2.py` and `r2.py` build the series.

# All infinite games with two courts

Pack of n cards with exactly two courts X, Y of penalties p, q (1 to 4, equal ranks allowed); the other n-2 cards are blanks. Put m = 2n-3.

**Form.** On a cycle both players win tricks: a player who never wins loses every card paid. A won pile ends with the last court played and its penalty in blanks. If both courts were played in one trick, the winner would hold both and the opponent only blanks; the opponent could never win again. So at every position of a cycle the hands are `-^a X -^p` and `-^b Y -^q` with a, b >= 0 and a+b = s = n-2-p-q, and each trick contains one court.

**Coordinate.** x = a+p if the holder of X leads, x = -(b+q) mod m if the holder of Y leads.

**Theorem.** One trick is the map x -> 2x mod m. The game is infinite if and only if the orbit of x under doubling contains none of 1, 3, ..., 2p-1 and none of -1, -3, ..., -(2q-1) modulo m.

**Proof.** Let the holder of X lead; the other case follows by exchanging X and Y and the sign. Put u = a+p.
- a <= b. Both play a blanks, then X is played, and the opponent has b-a blanks before Y. If b-a >= p, they pay p blanks. The leader keeps p blanks and wins 2a blanks, X and p blanks: new hand `-^(2a+p) X -^p`, same leader, and the new value is 2a+2p = 2u. If b-a < p, Y is played as an answer to X, and the game ends (see Form).
- a > b. The leader plays b+1 blanks, the opponent b, then Y. If a-b-1 >= q, the leader pays q blanks. The new leader is the holder of Y with q+(2b+1) blanks before Y, so the new value is -(2b+1+2q). Since m = 2s+2p+2q+1 and u = s-b+p, 2u-m = -(2b+1+2q). If a-b-1 < q, X is played as an answer to Y, and the game ends.
- The leading holder of X has u = a+p with 0 <= a <= s, so p <= u <= n-2-q. In the first case b-a >= p means 2u <= s+p = n-2-q: the trick is completed exactly if the new value is again the value of a position. The second case gives the same for the holder of Y.
- Which residues are not positions? Those with u < p or n-2-q < u <= n-2 for X, and those with u < q or n-2-p < u <= n-2 for Y. If u = n-2-i for X with 0 <= i < q, then 2u = -(2i+1) mod m, one of the excluded numbers; for Y in the same way 2i+1 with i < p. If u < p, then u is a power of 2 times an odd number below p, so its orbit contains an excluded number. Conversely each excluded number 2i+1 or -(2i+1) is the double of such a residue. So an orbit consists of positions only if and only if it contains no excluded number.
- Doubling is a permutation modulo the odd number m. An orbit of positions only is a cycle of the game; on any other orbit the play reaches a residue that is not a position, and there the game ends. QED

**Consequences.**
1. *No lead-in:* doubling is a permutation, so a position of the form above whose game is infinite lies itself on a cycle.
2. *Two Jacks:* an infinite game exists if and only if 2 and -1 do not generate all residues prime to m together with m prime; that is, there is none exactly if 2n-3 is prime and every residue is plus or minus a power of 2. Sizes without one: 4, 5, 7, 8, 11, 13, 16, 20, 25, 28, 31, 32, 35, 37, 41, 43, 52, ... At 52 cards, m = 101 is prime and 2 is a primitive root. The excluded numbers of every pair contain 1 and -1, so the standard size of 52 cards has no infinite game with only two courts, whatever their ranks.
3. *Every multiple of 3* from 15 cards on has an infinite game for every pair of courts: x = m/3 gives an orbit of length 2.
4. *Infinitely many sizes without an infinite game* for two Jacks would follow from Artin's conjecture on primitive roots for 2; this is open.
5. The length of a cycle is the length of an orbit of doubling, for equal ranks up to the sign.

**Checks.** `thm.py`: every position of the form, all ten pairs, up to 130 cards, 155,000 positions: one trick is x -> 2x, and every excluded orbit ends. `brute.cpp`: every position without any assumption, up to 40 cards, number of positions on cycles equal to the theorem for 312 of 312 packs.

# More courts

**Not new:** the following family is a special case of the gap formula of paper 3 (Theorem "Gap formula", all l_t = 1 and equal courts X_t). It is kept only as a short example with its own proof. New, as far as known, is the complete classification for two courts above; Paulhus (1999) still has to be compared.

**Theorem (k courts).** Let one player hold k-1 courts of penalty p, each with g blanks before it, and the other player one court of penalty q with b blanks before it, where g = 2b+1+2q-p and b+q >= p. With the first player to lead, the position returns after two tricks. It has n = (k-1)(2b+2+2q-p)+b+p+q+1 cards. For k Jacks: n = 3k+(2k-1)b, b = 0, 1, 2, ...

**Proof.** First trick: the leader plays b+1 blanks, the other player b and their court; the leader pays q blanks. The front gap is then a = g-b-1-q = b+q-p >= 0, the other player leads with b' = 2b+1+q blanks before their court. Second trick: a < b', so the other player plays a+1 blanks, the first player a and their court, and p blanks are paid. The other player keeps b'-a-1-p = b blanks before the court. The first player puts 2a+1 blanks, the court and p blanks under the p blanks at the end of their hand: the new gap has p+2a+1 = 2b+1+2q-p = g blanks. This is the first position. QED

So k Jacks have an infinite game at every size 3k+(2k-1)b: two Jacks 6, 9, 12, ...; three Jacks 9, 14, 19, ...; four Jacks 12, 19, 26, ...
`fam.py`: 37,050 cases with k up to 40 and all pairs of ranks, no exception.

**Three courts, all cycles by computer, 5 to 154 cards** (`three.cpp`, `ex.cpp`). Sizes without an infinite game: JJJ 5-7, 11, 16, 17, 20, 28, 32, 46, 50, 83, 92, 97, 98, 107, 118, 127, 133; JJQ 5-7, 9, 10, 12, 13, 18, 43; JQK 5-13, 17-19, 22, 24, 27, 29, 42. No single doubling map describes them: a trick of one court multiplies volumes by 2, but the maps for the two winners differ, and tricks with two courts occur.

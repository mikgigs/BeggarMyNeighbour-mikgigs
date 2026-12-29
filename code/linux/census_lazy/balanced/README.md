# lcbal: the exact census in numbered pieces

`lcbal.c` is the lazy census of the full pack (`../skel_j0/lazycensus_skel.c`, no learned cut) with the work cut into
numbered start pieces, so that a long search can be shared between machines and resumed:

- `UFIRST`, `ULAST`: run only the pieces in this range (the numbering is fixed by the size and by `M0MIN`, `SPLITK`).
- `USTEP`, `UOFF`: run only the pieces q with q % USTEP == UOFF (an interleaved chunk: USTEP=4097, UOFF = chunk number).
- `RESUME=file`: skip the pieces that already have a D line in that file. To resume an interrupted chunk: `RESUME=C0123.txt ... >> C0123.txt`.
- `M0MIN`: only cycles whose smaller hand never drops below this many cards.
- Output, as each piece ends: `D piece m0 positions cycles seconds`, and `C piece cycle` for each cycle (census start form).
- `UNITOF="T0 T1 A F0 F1"`: print the piece that holds a given start (tail courts, split, first cards) and stop.

Build: `gcc -O3 -march=native -fopenmp -o lcbal lcbal.c -lm`. Used for the balanced census at 52 cards
([`contribute/BALANCED_52.md`](../../../../contribute/BALANCED_52.md)).

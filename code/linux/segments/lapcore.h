/* lap: segment map g. lap(s): register "J-", tape hand = s + sentinel, tape leads; play tricks until the register is
   exactly "J-" with the tape to lead. Valid iff the tape read exactly s (all of it, nothing beyond) and no hand ran out.
   g(s) = "-" + (piles won by the tape, concatenated) minus its last "-".
   Mode 1: check against lap_rules (chunk -> g) of the bank. Mode 2: random segments of a composition: validity, orbits. */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
static int pen(int c) { return c == 'J' ? 1 : c == 'Q' ? 2 : c == 'K' ? 3 : c == 'A' ? 4 : 0; }
typedef struct { char c[256]; int h, n; } Q;
static int pop(Q *q) { if (!q->n) return 0; int x = q->c[q->h]; q->h = (q->h + 1) & 255; q->n--; return x; }
static void push(Q *q, int x) { q->c[(q->h + q->n) & 255] = x; q->n++; }
/* returns length of g written into out, -1 invalid */
static int lap(const char *s, char *out) {
    int L = strlen(s); Q R = {0}, T = {0}; push(&R, 'J'); push(&R, '-'); for (int i = 0; i < L; i++) push(&T, s[i]); push(&T, 'X');   /* X sentinel */
    int p = 1, read = 0, ol = 0, tricks = 0; char wr[512]; int wl = 0;   /* p: 0 register, 1 tape */
    for (;;) { char pile[256]; int np = 0, battle = 0, to = 1;
        while (to > 0) { Q *h = p ? &T : &R; if (!h->n) return -1; int c = pop(h); if (c == 'X') return -1; if (p) read++; pile[np++] = c;
            if (c == '-') { if (battle) to--; else p ^= 1; } else { battle = 1; to = pen(c); p ^= 1; } }
        int w = p ^ 1; Q *wh = w ? &T : &R; for (int i = 0; i < np; i++) push(wh, pile[i]); if (w == 1) { memcpy(wr + wl, pile, np); wl += np; }
        p = w; tricks++; if (tricks > 10000) return -1;
        if (p == 1 && R.n == 2 && R.c[R.h] == 'J' && R.c[(R.h + 1) & 255] == '-') break; }
    if (read != L) return -1;
    if (wl < 2 || wr[wl - 1] != '-') return -1;
    out[0] = '-'; memcpy(out + 1, wr, wl - 1); out[wl] = 0; return wl; }

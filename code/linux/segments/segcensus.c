/* segcensus N: all valid segments for packs of size N (segment = cards over {-,Q,K,A} then J; blanks <= N-18, each of
   Q/K/A <= 4), by a lap simulation that reveals tape cards lazily (depth-first). Valid: the lap (register "J-", tape
   leads) reads exactly the segment and returns to register "J-" with the tape to lead. Prints "s g(s)". */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
static int pen(int c) { return c == 'J' ? 1 : c == 'Q' ? 2 : c == 'K' ? 3 : c == 'A' ? 4 : 0; }
typedef struct { char c[128]; int h, n; } Qu;
typedef struct { Qu R, T; char seg[128]; int sl, segdone; int p; char pile[128]; int np, battle, to; char wr[256]; int wl; int tricks; int bl, cq, ck, ca; } St;
static int BMAX; static long leaves, valid;
static int pop(Qu *q) { int x = q->c[q->h]; q->h = (q->h + 1) & 127; q->n--; return x; }
static void push(Qu *q, int x) { q->c[(q->h + q->n) & 127] = x; q->n++; }
static void run(St *s);
static void reveal(St *s) {   /* the tape needs a card it has not read yet: branch */
    if (s->segdone) { leaves++; return; }   /* would read past the Jack: invalid */
    const char opts[5] = {'-', 'Q', 'K', 'A', 'J'};
    for (int o = 0; o < 5; o++) { char c = opts[o];
        if (c == '-' && s->bl >= BMAX) continue; if (c == 'Q' && s->cq >= 4) continue; if (c == 'K' && s->ck >= 4) continue; if (c == 'A' && s->ca >= 4) continue;
        St t = *s; t.seg[t.sl++] = c; if (c == '-') t.bl++; else if (c == 'Q') t.cq++; else if (c == 'K') t.ck++; else if (c == 'A') t.ca++; else t.segdone = 1;
        push(&t.T, c); run(&t); } }
static void run(St *s) {
    for (;;) {
        while (s->to > 0) { Qu *h = s->p ? &s->T : &s->R;
            if (!h->n) { if (s->p) { reveal(s); return; } leaves++; return; }   /* register empty: game over */
            int c = pop(h); s->pile[s->np++] = c;
            if (c == '-') { if (s->battle) s->to--; else s->p ^= 1; } else { s->battle = 1; s->to = pen(c); s->p ^= 1; } }
        int w = s->p ^ 1; Qu *wh = w ? &s->T : &s->R;
        /* the tape's unread part is still lazy: piles won by the tape go behind the (unknown) rest of the tape - they are
           never read in this lap if the lap stays inside the segment, so keep them aside */
        if (w == 1) { memcpy(s->wr + s->wl, s->pile, s->np); s->wl += s->np; } else for (int i = 0; i < s->np; i++) push(wh, s->pile[i]);
        s->p = w; s->np = 0; s->battle = 0; s->to = 1; if (++s->tricks > 400) { leaves++; return; }
        if (s->p == 1 && s->R.n == 2 && s->R.c[s->R.h] == 'J' && s->R.c[(s->R.h + 1) & 127] == '-') {
            leaves++;
            if (s->segdone && s->T.n == 0 && s->wl >= 2 && s->wr[s->wl - 1] == '-') { valid++; s->seg[s->sl] = 0; char g[256]; g[0] = '-'; memcpy(g + 1, s->wr, s->wl - 1); g[s->wl] = 0; printf("%s %s\n", s->seg, g); }
            return; }
    }
}
int main(int argc, char **argv) {
    int N = atoi(argv[1]); BMAX = N - 18; St s; memset(&s, 0, sizeof s); push(&s.R, 'J'); push(&s.R, '-'); s.p = 1; s.to = 1;
    run(&s); fprintf(stderr, "N=%d: leaves %ld, valid segments %ld\n", N, leaves, valid); return 0; }

/* Jack-closing test. Prediction: games whose early tricks are mostly closed by a Jack run long / never end.
   mode 0: random standard 52-card deals (26/26), player 0 leads.
   mode 1: J- seed: smaller hand "J-", bigger hand = random order of the other 50 cards, bigger hand leads.
   Play up to MAXT tricks (still running = loop). Only games that survive W tricks are scored: share s of the first W
   tricks closed by a Jack; bins of s (10 bins) -> games, mean total cards, share with > 2000 tricks, share still running.
   usage: jshare MODE GAMES SEED [W=200] [MAXT=20000] */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#define CAP 128
typedef struct { char c[CAP]; int h, n; } Q;
static void push(Q *q, char x) { q->c[(q->h + q->n++) % CAP] = x; }
static char pop(Q *q) { char x = q->c[q->h]; q->h = (q->h + 1) % CAP; q->n--; return x; }
static int pen(char c) { return c == 'J' ? 1 : c == 'Q' ? 2 : c == 'K' ? 3 : c == 'A' ? 4 : 0; }
static unsigned long long rs;
static unsigned rnd(void) { rs ^= rs << 13; rs ^= rs >> 7; rs ^= rs << 17; return (unsigned)(rs >> 11); }
int main(int argc, char **argv) {
    int mode = atoi(argv[1]); long G = atol(argv[2]); rs = 88172645463325252ULL ^ (unsigned long long)atol(argv[3]) * 2654435761ULL;
    int W = argc > 4 ? atoi(argv[4]) : 200, MAXT = argc > 5 ? atoi(argv[5]) : 20000;
    long nb[11] = {0}, lg[11] = {0}, inf[11] = {0}; double cards[11] = {0}; long surv = 0, totinf = 0;
    const char *full = "AAAAKKKKQQQQJJJJ------------------------------------";
    char d[64];
    for (long g = 0; g < G; g++) {
        Q h[2]; h[0].h = h[0].n = h[1].h = h[1].n = 0; int p = 0;
        if (mode == 0) {
            memcpy(d, full, 52);
            for (int i = 51; i > 0; i--) { int j = rnd() % (i + 1); char t = d[i]; d[i] = d[j]; d[j] = t; }
            for (int i = 0; i < 26; i++) push(&h[0], d[i]);
            for (int i = 26; i < 52; i++) push(&h[1], d[i]);
        } else {
            /* the rest: 4A 4K 4Q 3J 35 blanks */
            memcpy(d, "AAAAKKKKQQQQJJJ-----------------------------------", 50);
            for (int i = 49; i > 0; i--) { int j = rnd() % (i + 1); char t = d[i]; d[i] = d[j]; d[j] = t; }
            for (int i = 0; i < 50; i++) push(&h[0], d[i]);
            push(&h[1], 'J'); push(&h[1], '-');
        }
        int t, jc = 0, ct = 0; long cp = 0; char pile[128];
        for (t = 0; t < MAXT && h[0].n && h[1].n; t++) {
            int np = 0, tp = 1, battle = 0; char last = 0;
            while (tp > 0 && h[p].n) {
                char c = pop(&h[p]); pile[np++] = c;
                if (c == '-') { if (battle) tp--; else p ^= 1; }
                else { battle = 1; tp = pen(c); last = c; p ^= 1; }
            }
            cp += np;
            if (tp > 0) break;
            p ^= 1;
            for (int i = 0; i < np; i++) push(&h[p], pile[i]);
            if (t < W) { ct++; if (last == 'J') jc++; }
        }
        if (t < W) continue;           /* scored only if it survived W tricks */
        surv++;
        int b = jc * 10 / W; if (b > 10) b = 10;
        nb[b]++; cards[b] += cp; if (cp > 3000) lg[b]++; if (t == MAXT) { inf[b]++; totinf++; }
    }
    printf("mode %d games %ld survived %d tricks: %ld, still running at %d tricks: %ld\n", mode, G, W, surv, MAXT, totinf);
    printf("J share of first %d tricks | games | mean cards | >3000 cards | still running\n", W);
    for (int b = 0; b <= 10; b++) if (nb[b])
        printf("%3d-%3d%% | %9ld | %9.0f | %8.4f%% | %8.4f%%\n", b * 10, b * 10 + 9, nb[b], cards[b] / nb[b], 100.0 * lg[b] / nb[b], 100.0 * inf[b] / nb[b]);
    return 0;
}

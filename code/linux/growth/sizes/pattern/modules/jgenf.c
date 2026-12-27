/* Front mode: stdin lines FRONT (known climb front); the bigger hand = FRONT + unknown cards for the rest of the pack (size N = len(FRONT)+unknown+2, argv[4], default 52).
   Jack-closing generator. Smaller hand "J-", bigger hand = 50 unknown cards (pool 4A 4K 4Q 3J 35 blanks); the bigger
   hand leads. Unknown cards are fixed when they are played, by a policy that favours Jack-closing tricks:
     against a J (penalty running): blank with prob PB, else a court;
     against Q/K/A: a court with prob PC (pass the trick on), else blank; a court chosen as J with prob QJ, else Q/K/A;
     no battle yet: court with prob P0, else blank.
   If the wanted kind is exhausted the other kind is taken. Policy parameters drawn per game (uniform in ranges) for
   variety. When every card is fixed the game goes on by the rules; still running after MAXT tricks -> print
   "a/b p" (state at the end) and the deal of the bigger hand as generated. Usage: jgen GAMES SEED [MAXT=20000] */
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
static double U(void) { return (rnd() & 0xffffff) / 16777216.0; }
int pool[5]; /* counts: 0 blank, 1 J, 2 Q, 3 K, 4 A */
static const char SYM[5] = {'-', 'J', 'Q', 'K', 'A'};
static char take_court(double qj) {
    int nc = pool[1] + pool[2] + pool[3] + pool[4];
    if (!nc) { pool[0]--; return '-'; }
    if (pool[1] && U() < qj) { pool[1]--; return 'J'; }
    int hi = pool[2] + pool[3] + pool[4];
    if (!hi) { pool[1]--; return 'J'; }
    int r = rnd() % hi;
    for (int k = 2; k <= 4; k++) { if (r < pool[k]) { pool[k]--; return SYM[k]; } r -= pool[k]; }
    return '?';
}
static char take_blank(double qj) { if (pool[0]) { pool[0]--; return '-'; } return take_court(qj); }
int main(int argc, char **argv) {
    int NEU = getenv("NEUTRAL") != NULL;
    long G = atol(argv[1]); rs = 0x9E3779B97F4A7C15ULL ^ (unsigned long long)atol(argv[2]) * 6364136223846793005ULL;
    int MAXT = argc > 3 ? atoi(argv[3]) : 20000, N = argc > 4 ? atoi(argv[4]) : 52; long found = 0, filled = 0;
    char front[128];
    while (fgets(front, sizeof front, stdin)) {
    int FL = strcspn(front, "\r\n"); front[FL] = 0;
    int fc[5] = {0}; for (int i = 0; i < FL; i++) for (int k = 0; k < 5; k++) if (front[i] == SYM[k]) fc[k]++;
    int U0 = N - 2 - FL;
    int base[5] = {N - 16 - 1 - fc[0], 3 - fc[1], 4 - fc[2], 4 - fc[3], 4 - fc[4]};
    if (U0 <= 0 || base[0] < 0 || base[1] < 0 || base[2] < 0 || base[3] < 0 || base[4] < 0) continue;
    for (long g = 0; g < G; g++) {
        double PB = 0.85 + 0.15 * U(), PC = 0.3 + 0.6 * U(), QJ = 0.2 + 0.6 * U(), P0 = 0.05 + 0.4 * U();
        int unknown = U0; for (int k = 0; k < 5; k++) pool[k] = base[k];
        Q h[2]; h[0].h = h[0].n = h[1].h = h[1].n = 0;
        for (int i = 0; i < FL; i++) push(&h[0], front[i]);
        for (int i = 0; i < U0; i++) push(&h[0], '?');
        push(&h[1], 'J'); push(&h[1], '-');
        char deal[64]; int nd = 0; int p = 0, t; char pile[128];
        for (t = 0; t < MAXT && h[0].n && h[1].n; t++) {
            int np = 0, tp = 1, battle = 0; char cur = 0;
            while (tp > 0 && h[p].n) {
                char c = pop(&h[p]);
                if (c == '?' && NEU) {
                    int tot = pool[0] + pool[1] + pool[2] + pool[3] + pool[4], r = rnd() % tot, k = 0;
                    while (r >= pool[k]) r -= pool[k++];
                    pool[k]--; c = SYM[k]; unknown--; if (nd < 63) deal[nd++] = c;
                } else if (c == '?') {
                    if (!battle) c = U() < P0 ? take_court(QJ) : take_blank(QJ);
                    else if (cur == 'J') c = U() < PB ? take_blank(QJ) : take_court(QJ);
                    else c = U() < PC ? take_court(QJ) : take_blank(QJ);
                    unknown--; if (nd < 63) deal[nd++] = c;
                }
                pile[np++] = c;
                if (c == '-') { if (battle) tp--; else p ^= 1; }
                else { battle = 1; tp = pen(c); cur = c; p ^= 1; }
            }
            if (tp > 0) break;
            p ^= 1;
            for (int i = 0; i < np; i++) push(&h[p], pile[i]);
        }
        if (!unknown) filled++;
        if (t == MAXT && !unknown) {
            found++; deal[nd] = 0;
            for (int i = 0; i < h[0].n; i++) putchar(h[0].c[(h[0].h + i) % CAP]);
            putchar('/');
            for (int i = 0; i < h[1].n; i++) putchar(h[1].c[(h[1].h + i) % CAP]);
            printf(" %d\t%s%s\n", p, front, deal);
        }
    }
    }
    fprintf(stderr, "games %ld all cards fixed %ld still running %ld\n", G, filled, found);
    return 0;
}

/* Generator from the climb lemma: state = smaller hand "J-", bigger hand = FRONT + random rest, bigger hand leads.
   The rest holds the remaining cards of the full pack (4A 4K 4Q 4J, n-16 blanks) not in FRONT or "J-".
   Play up to 20000 tricks; a game still running is printed as "a/b p" (a = player 0 hand).
   Usage: seedcyc N GAMES SEED FRONT [SUFFIX]   (FRONT may be "x" for empty) */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
static uint64_t s;
static uint64_t rnd(void) { s ^= s << 13; s ^= s >> 7; s ^= s << 17; return s; }
#define CAP 128
typedef struct { char c[CAP]; int h, n; } Q;
static void push(Q *q, char x) { q->c[(q->h + q->n++) % CAP] = x; }
static char pop(Q *q) { char x = q->c[q->h]; q->h = (q->h + 1) % CAP; q->n--; return x; }
static int pen(char c) { return c == 'J' ? 1 : c == 'Q' ? 2 : c == 'K' ? 3 : c == 'A' ? 4 : 0; }
int main(int argc, char **argv) {
    int N = atoi(argv[1]); long G = atol(argv[2]); s = 88172645463325252ULL ^ (uint64_t)atol(argv[3]) * 2654435761ULL;
    const char *F = strcmp(argv[4], "x") ? argv[4] : ""; int lf = strlen(F); const char *U = argc > 5 ? argv[5] : ""; int lu = strlen(U);
    int cnt[128] = {0}; cnt['A'] = cnt['K'] = cnt['Q'] = cnt['J'] = 4; cnt['-'] = N - 16; cnt['J']--; cnt['-']--;
    for (int i = 0; i < lf; i++) cnt[(int)F[i]]--; for (int i = 0; i < lu; i++) cnt[(int)U[i]]--;
    char rest[64]; int lr = 0; const char *rk = "AKQJ-";
    for (int r = 0; r < 5; r++) { if (cnt[(int)rk[r]] < 0) { fprintf(stderr, "bad front\n"); return 1; } for (int k = 0; k < cnt[(int)rk[r]]; k++) rest[lr++] = rk[r]; }
    long found = 0;
    for (long g = 0; g < G; g++) {
        for (int i = lr - 1; i > 0; i--) { int j = rnd() % (i + 1); char t = rest[i]; rest[i] = rest[j]; rest[j] = t; }
        Q h[2]; h[0].h = h[0].n = h[1].h = h[1].n = 0;
        for (int i = 0; i < lf; i++) push(&h[0], F[i]);
        for (int i = 0; i < lr; i++) push(&h[0], rest[i]); for (int i = 0; i < lu; i++) push(&h[0], U[i]);
        push(&h[1], 'J'); push(&h[1], '-');
        int p = 0, t; char pile[64];
        for (t = 0; t < 20000 && h[0].n && h[1].n; t++) {
            int np = 0, battle = 0, tp = 1;
            while (tp > 0 && h[p].n) {
                char c = pop(&h[p]); pile[np++] = c;
                if (c == '-') { if (battle) tp--; else p ^= 1; }
                else { battle = 1; tp = pen(c); p ^= 1; }
            }
            if (tp > 0) break;
            p ^= 1;
            for (int i = 0; i < np; i++) push(&h[p], pile[i]);
        }
        if (t == 20000) {
            found++;
            for (int i = 0; i < h[0].n; i++) putchar(h[0].c[(h[0].h + i) % CAP]);
            putchar('/');
            for (int i = 0; i < h[1].n; i++) putchar(h[1].c[(h[1].h + i) % CAP]);
            printf(" %d\n", p);
        }
    }
    fprintf(stderr, "n=%d front=%s games=%ld infinite=%ld\n", N, F, G, found);
    return 0;
}

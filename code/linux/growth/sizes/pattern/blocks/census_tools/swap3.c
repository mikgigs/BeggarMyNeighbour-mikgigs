/* Block-swap symmetry test. For a sample of full-pack cycles: at every trick boundary of one period, split the leader's
   hand into segments ending at a Jack (blanks included; the rest after the last Jack is the tail). For every pair of
   neighbouring segments, swap them and play the new position: does it return to itself (= a cycle position)?
   Print per cycle-size totals: swaps tried, swaps giving a cycle; plus first examples. Usage: swap BANK.gz EVERY */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#define CAP 128
static inline int pen(char c) { return c == 'J' ? 1 : c == 'Q' ? 2 : c == 'K' ? 3 : c == 'A' ? 4 : 0; }
typedef struct { char c[CAP]; int h, n; } Q;
static void push(Q *q, char x) { q->c[(q->h + q->n++) % CAP] = x; }
static char pop(Q *q) { char x = q->c[q->h]; q->h = (q->h + 1) % CAP; q->n--; return x; }
static int trick(Q h[2], int *p) {
    char pile[CAP]; int n = 0, battle = 0, tp = 1, q = *p;
    while (tp > 0) { if (!h[q].n) return 1; char c = pop(&h[q]); pile[n++] = c;
        if (c == '-') { if (battle) tp--; else q ^= 1; } else { battle = 1; tp = pen(c); q ^= 1; } }
    q ^= 1; for (int k = 0; k < n; k++) push(&h[q], pile[k]); *p = q; return 0;
}
static void str(Q *q, char *s) { for (int i = 0; i < q->n; i++) s[i] = q->c[(q->h + i) % CAP]; s[q->n] = 0; }
static void load(Q *q, const char *s) { q->h = 0; q->n = 0; for (; *s; s++) push(q, *s); }
static int on_cycle(const char *a, const char *b) {   /* a to move; returns 1 if the position recurs */
    Q h[2]; load(&h[0], a); load(&h[1], b); int p = 0; char x[CAP], y[CAP];
    for (int t = 0; t < 20000; t++) { if (trick(h, &p)) return 0;
        if (p == 0 && h[0].n == (int)strlen(a)) { str(&h[0], x); str(&h[1], y); if (!strcmp(x, a) && !strcmp(y, b)) return 1; } }
    return 0;
}

/* local test: play from (a,b), player 0 to move; record at the trick ends where player 0 has played exactly c0, c1, c2
   cards: closed flags, the piles player 0 received between them, and the follower hand at c2 */
static int seg(const char *a, const char *b, int c0, int c1, int c2, char *pX, char *pY, char *fe) {
    Q h[2]; load(&h[0], a); load(&h[1], b); int p = 0, pops0 = 0, got = 0; char out[4096]; int on = 0, s0 = -1, s1 = -1;
    if (c0 == 0) { s0 = 0; got |= 1; }
    for (int t = 0; t < 5000 && pops0 < c2; t++) {
        char pile[CAP]; int n = 0, battle = 0, tp = 1, q = p;
        while (tp > 0) { if (!h[q].n) return 0; char c = pop(&h[q]); if (q == 0) pops0++; pile[n++] = c;
            if (c == '-') { if (battle) tp--; else q ^= 1; } else { battle = 1; tp = pen(c); q ^= 1; } }
        q ^= 1; for (int k = 0; k < n; k++) push(&h[q], pile[k]); p = q;
        if (q == 0) { memcpy(out + on, pile, n); on += n; }
        if (pops0 == c0) { s0 = on; got |= 1; } if (pops0 == c1) { s1 = on; got |= 2; } if (pops0 == c2) got |= 4;
    }
    if (got != 7) return 0;
    memcpy(pX, out + s0, s1 - s0); pX[s1 - s0] = 0; memcpy(pY, out + s1, on - s1); pY[on - s1] = 0; str(&h[1], fe); return 1;
}
int main(int argc, char **argv) {
    char cmd[600]; snprintf(cmd, sizeof cmd, "zcat %s", argv[1]); FILE *z = popen(cmd, "r"); int every = atoi(argv[2]);
    char line[512]; long k = 0, tried[80] = {0}, good[80] = {0}, shown = 0;
    while (fgets(line, sizeof line, z)) {
        char key[200], pack[40]; int n; if (sscanf(line, "%199s %39s %d", key, pack, &n) != 3) continue;
        if (strcmp(pack, "AAAAJJJJKKKKQQQQ") || n > 52 || n % 2) continue;
        if (k++ % every) continue;
        char *sl = strchr(key, '/'); *sl = 0; Q h[2]; load(&h[0], key); load(&h[1], sl + 1); int p = 0;
        char a0[CAP], b0[CAP]; strcpy(a0, key); strcpy(b0, sl + 1);
        for (int t = 0; t < 2000; t++) {
            char A[CAP], B[CAP]; str(&h[p], A); str(&h[p ^ 1], B);
            int cut[20], nc = 0, L = strlen(A); cut[nc++] = 0;
            for (int i = 0; i < L; i++) if (A[i] == 'J') cut[nc++] = i + 1;
            for (int s = 0; s + 2 < nc + (cut[nc - 1] == L ? 0 : 0) && s + 2 < nc; s++) {
                int x0 = cut[s], x1 = cut[s + 1], x2 = cut[s + 2]; char N[CAP];
                memcpy(N, A, x0); memcpy(N + x0, A + x1, x2 - x1); memcpy(N + x0 + x2 - x1, A + x0, x1 - x0); strcpy(N + x2, A + x2);
                if (!strcmp(N, A)) continue;
                { int g = on_cycle(N, B); tried[n]++; good[n] += g; char X[CAP], Y[CAP]; memcpy(X, A + x0, x1 - x0); X[x1 - x0] = 0; memcpy(Y, A + x1, x2 - x1); Y[x2 - x1] = 0; char aX[600], aY[600], af[CAP], bY[600], bX[600], bf[CAP]; int ca = seg(A, B, x0, x1, x2, aX, aY, af), cb = seg(N, B, x0, x0 + x2 - x1, x2, bY, bX, bf); int lc = ca && cb && !strcmp(af, bf) && !strcmp(aX, bX) && !strcmp(aY, bY); int fs = ca && cb && !strcmp(af, bf); fprintf(stderr, "%d\t%d\t%s\t%s\t%s\t%s\t%ld\t%d\t%d\t%d\t%d\n", g, n, X, Y, A, B, k, ca, cb, fs, lc); }
            }
            if (trick(h, &p)) break;
            char x[CAP], y[CAP]; str(&h[p], x); str(&h[p ^ 1], y);
            if (!strcmp(x, a0) && !strcmp(y, b0)) break;
        }
    }
    for (int n = 0; n < 80; n++) if (tried[n]) printf("n=%d swaps %ld give a cycle %ld (%.1f%%)\n", n, tried[n], good[n], 100.0 * good[n] / tried[n]);
    return 0;
}

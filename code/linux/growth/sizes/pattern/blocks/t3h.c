/* T3: free-court early stop in the all-A cell search. Usage: t3 N PATTERN STOP(0|1)
   PATTERN uses * for free courts; the search word has A there, flagged free. Every placement of the blanks (gap before
   each court; last gap of each hand fixed to the penalty of its last court) is played from (hand A, hand B, A leads).
   On-cycle test: the start position must come back (ranks only, flags ignored); Brent stops other cycles; cap 100000
   tricks. STOP=1: drop a placement as soon as a trick is won by a free card.
   Output: placements, hits, hits where a free card wins at some trick of the cycle (other pattern), capped, time;
   hit lines "H <own|other> A/B" to stdout. Build: gcc -O3 -fopenmp -o t3 t3.c */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <omp.h>
#define CAP 128
#define FREE 0x80
typedef struct { unsigned char c[CAP]; int h, n; } Qh;
static _Thread_local int READ0, READ1, ORIG0, ORIG1, POPS0, POPS1;
static inline void push(Qh *q, unsigned char x) { q->c[(q->h + q->n++) % CAP] = x; }
static inline unsigned char pop(Qh *q) { unsigned char x = q->c[q->h]; q->h = (q->h + 1) % CAP; q->n--; return x; }
static inline int pen(unsigned char c) { c &= 0x7f; return c == 'J' ? 1 : c == 'Q' ? 2 : c == 'K' ? 3 : c == 'A' ? 4 : 0; }
typedef struct { unsigned char a[64], b[64]; int na, nb, p; } St;
static void snap(Qh *h, int p, St *s) {
    s->na = h[0].n; s->nb = h[1].n; s->p = p;
    for (int i = 0; i < h[0].n; i++) s->a[i] = h[0].c[(h[0].h + i) % CAP] & 0x7f;
    for (int i = 0; i < h[1].n; i++) s->b[i] = h[1].c[(h[1].h + i) % CAP] & 0x7f;
}
static int eq(St *x, St *y) { return x->na == y->na && x->nb == y->nb && x->p == y->p && !memcmp(x->a, y->a, x->na) && !memcmp(x->b, y->b, x->nb); }
/* one trick; returns winner or -1 if game ended; *freewin set if the trick was won by a free card */
static int trick(Qh *h, int *p, int *freewin) {
    unsigned char pile[128]; int np = 0, battle = 0, tp = 1; unsigned char last = 0;
    while (tp > 0 && h[*p].n) {
        if (*p == 0) POPS0++; else POPS1++;
        unsigned char c = pop(&h[*p]); pile[np++] = c;
        if ((c & 0x7f) != '-') { if (*p == 0 && POPS0 <= ORIG0) READ0++; if (*p == 1 && POPS1 <= ORIG1) READ1++; }
        if ((c & 0x7f) == '-') { if (battle) tp--; else *p ^= 1; }
        else { battle = 1; tp = pen(c); last = c; *p ^= 1; }
    }
    if (tp > 0) return -1;
    *p ^= 1; for (int i = 0; i < np; i++) push(&h[*p], pile[i]);
    *freewin = (last & FREE) != 0; return *p;
}
int main(int argc, char **argv) {
    int N = atoi(argv[1]); const char *pat = argv[2]; int STOP = atoi(argv[3]);
    char A[32], B[32]; const char *sl = strchr(pat, '/'); int la = sl - pat, lb = strlen(sl + 1);
    memcpy(A, pat, la); A[la] = 0; strcpy(B, sl + 1);
    int nc = la + lb; unsigned char crt[32];
    for (int i = 0; i < la; i++) crt[i] = A[i] == '*' ? ('A' | FREE) : A[i];
    for (int i = 0; i < lb; i++) crt[la + i] = B[i] == '*' ? ('A' | FREE) : B[i];
    int ta = pen(crt[la - 1]), tb = pen(crt[nc - 1]), bl = N - nc - ta - tb;
    if (bl < 0) { printf("no placements\n"); return 0; }
    /* enumerate compositions of bl into nc parts: iterate over the first gap in parallel */
    long tot = 0, hits = 0, other = 0, capped = 0; double t0 = omp_get_wtime();
    static long hist[40];
    #pragma omp parallel for schedule(dynamic, 1) reduction(+:tot,hits,other,capped)
    for (int g0 = 0; g0 <= bl; g0++) {
        int g[32]; g[0] = g0; int rest = bl - g0;
        /* first composition of rest into nc-1 parts: all in the last part */
        for (int i = 1; i < nc; i++) g[i] = 0; g[nc - 1] = rest;
        while (1) {
            tot++;
            Qh h[2]; h[0].h = h[0].n = h[1].h = h[1].n = 0;
            for (int i = 0; i < nc; i++) {
                int s = i < la ? 0 : 1;
                for (int k = 0; k < g[i]; k++) push(&h[s], '-');
                push(&h[s], crt[i]);
                if (i == la - 1) for (int k = 0; k < ta; k++) push(&h[0], '-');
            }
            for (int k = 0; k < tb; k++) push(&h[1], '-');
            ORIG0 = h[0].n; ORIG1 = h[1].n; POPS0 = POPS1 = READ0 = READ1 = 0;
            St st0, br; int p = 0; snap(h, p, &st0); br = st0; long lam = 1, pw = 1; int hit = 0, fw_any = 0, dead = 0;
            for (long t = 1; t <= 100000; t++) {
                int fw = 0; int w = trick(h, &p, &fw);
                if (w < 0) { dead = 1; break; }
                if (fw) { fw_any = 1; if (STOP) { dead = 1; break; } }
                St cur; snap(h, p, &cur);
                if (eq(&cur, &st0)) { hit = 1; break; }
                if (eq(&cur, &br)) { dead = 1; break; }          /* a cycle that does not contain the start */
                if (lam == pw) { br = cur; pw *= 2; lam = 0; }
                lam++;
                if (t == 100000) capped++;
            }
            if (hit) {
                hits++; if (fw_any) other++;
                #pragma omp critical
                {
                    printf("H %s ", fw_any ? "other" : "own");
                    for (int i = 0; i < st0.na; i++) putchar(st0.a[i]); putchar('/');
                    for (int i = 0; i < st0.nb; i++) putchar(st0.b[i]); putchar('\n');
                }
            }
            if (dead) {
                int r = READ0 + READ1;
                #pragma omp atomic
                hist[r]++;
            }
            /* next composition of rest over parts 1..nc-1 (reverse lexicographic) */
            int i = nc - 1; while (i > 1 && g[i] == 0) i--;
            if (i == 1) break;
            int v = g[i]; g[i] = 0; g[i - 1]++; g[nc - 1] = v - 1;
        }
    }
    long dsum = 0; for (int i = 0; i < 40; i++) dsum += hist[i];
    long cum = 0; for (int i = 0; i <= nc; i++) { cum += hist[i]; fprintf(stderr, "courts read %2d: %6.2f%% of deaths (cumulative %6.2f%%)\n", i, 100.0 * hist[i] / dsum, 100.0 * cum / dsum); }
    fprintf(stderr, "N=%d %s STOP=%d: placements %ld hits %ld (free card wins in the cycle: %ld) capped %ld time %.1f s\n",
            N, pat, STOP, tot, hits, other, capped, omp_get_wtime() - t0);
    return 0;
}

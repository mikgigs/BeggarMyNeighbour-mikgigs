// Pattern search: for each filled court word (16 courts, 'A/B' split, leader first) place the N-16 blanks in every way:
// a free number of blanks before each court, and after the last court of each hand exactly its penalty (a position
// at a trick boundary needs that, hand_ok). Every position that lies on a cycle (played out, Brent) is recorded once
// per cycle (all its positions go into 'seen'). Output: 'pos N period wordindex'. Progress per word on stdout.
// Usage: patsearch WORDFILE N LOG2SEEN OUTFILE     Build: gcc -O3 -march=native -fopenmp -o patsearch patsearch.c
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
#include <time.h>
#include <omp.h>
typedef unsigned __int128 u128;
static int val(char c) { switch (c) { case '-': return 0; case 'J': return 1; case 'Q': return 2; case 'K': return 3; case 'A': return 4; } return -1; }
static const char SYM[] = "-JQKA";
static u128 enc(const uint8_t *s, int n, int L) { u128 k = 0; for (int i = 0; i < n; i++) k = k * 5 + s[i]; return k | ((u128)L << 121); }
typedef struct { u128 *t; uint64_t mask, used; } Set;
static uint64_t hh(u128 k) { uint64_t a = (uint64_t)k, b = (uint64_t)(k >> 64); uint64_t x = a * 0x9E3779B97F4A7C15ULL ^ (b + 0x632BE59BD9B4E019ULL) * 0xC2B2AE3D27D4EB4FULL; x ^= x >> 29; return x; }
static void sinit(Set *S, int lg) { S->mask = (1ULL << lg) - 1; S->used = 0; S->t = calloc(S->mask + 1, sizeof(u128)); if (!S->t) exit(1); }
static void sput(Set *S, u128 k) { uint64_t i = hh(k) & S->mask; while (S->t[i]) { if (S->t[i] == k) return; i = (i + 1) & S->mask; } S->t[i] = k; S->used++; if (S->used * 10 > (S->mask + 1) * 8) { fprintf(stderr, "table full\n"); exit(2); } }
static int sget(const Set *S, u128 k) { uint64_t i = hh(k) & S->mask; while (S->t[i]) { if (S->t[i] == k) return 1; i = (i + 1) & S->mask; } return 0; }
typedef struct { uint8_t c[64]; int hd, n; } Q;
static inline int pop(Q *q) { int v = q->c[q->hd]; q->hd = (q->hd + 1) & 63; q->n--; return v; }
static inline void push(Q *q, int v) { q->c[(q->hd + q->n) & 63] = v; q->n++; }
static int trick(Q *h, int p) {
    uint8_t pile[64]; int np = 0, battle = 0, to_play = 1;
    while (to_play > 0) { if (!h[p].n) return -1; int c = pop(&h[p]); pile[np++] = c;
        if (c == 0) { if (battle) to_play--; else p ^= 1; } else { battle = 1; to_play = c; p ^= 1; } }
    p ^= 1; for (int i = 0; i < np; i++) push(&h[p], pile[i]);
    if (!h[0].n || !h[1].n) return -1; return p;
}
typedef struct { Q h[2]; int p; } G;
static void gset(G *g, const uint8_t *s, int n, int L) { memset(g, 0, sizeof *g); for (int i = 0; i < L; i++) push(&g->h[0], s[i]); for (int i = L; i < n; i++) push(&g->h[1], s[i]); }
static void gpos(const G *g, uint8_t *s, int *L) { int k = 0, p = g->p;
    for (int i = 0; i < g->h[p].n; i++) s[k++] = g->h[p].c[(g->h[p].hd + i) & 63]; *L = k;
    for (int i = 0; i < g->h[p ^ 1].n; i++) s[k++] = g->h[p ^ 1].c[(g->h[p ^ 1].hd + i) & 63]; }
static u128 gkey(const G *g, int n) { uint8_t s[64]; int L; gpos(g, s, &L); return enc(s, n, L); }
static int gstep(G *g) { int p = trick(g->h, g->p); if (p < 0) return 0; g->p = p; return 1; }
static int on_cycle(const uint8_t *s, int n, int L) {
    G hare; gset(&hare, s, n, L); u128 tort = enc(s, n, L); int power = 1, lam = 1, steps = 0;
    if (!gstep(&hare)) return 0; u128 hk = gkey(&hare, n);
    while (hk != tort) { if (power == lam) { tort = hk; power *= 2; lam = 0; } if (!gstep(&hare)) return 0; hk = gkey(&hare, n); lam++; if (++steps > 200000) return 0; }
    G g; gset(&g, s, n, L); u128 x = enc(s, n, L); for (int i = 0; i < lam; i++) gstep(&g); return gkey(&g, n) == x ? lam : 0;
}
static Set seen; static FILE *fo; static long nfound = 0;
static void record(const uint8_t *s, int n, int L, int lam, int wi) {
    #pragma omp critical
    {
        u128 k = enc(s, n, L);
        if (!sget(&seen, k)) {
            G g; gset(&g, s, n, L);
            for (int t = 0; t < lam; t++) { sput(&seen, gkey(&g, n)); gstep(&g); }
            nfound++;
            char a[80]; for (int x = 0; x < n; x++) a[x] = SYM[s[x]]; a[n] = 0; memmove(a + L + 1, a + L, n + 1 - L); a[L] = '/';
            fprintf(fo, "%s %d %d %d\n", a, n, lam, wi); fflush(fo);
        }
    }
}
// word: courts of hand A (cA), courts of hand B (cB); gaps g[0..cA+cB-1] before each court; trailing = penalty of last court
static int N, cA, cB, cw[32], NG, BL;
static long tests_w;
static void build_test(const int *g, int wi) {
    uint8_t s[64]; int k = 0;
    for (int i = 0; i < cA; i++) { for (int j = 0; j < g[i]; j++) s[k++] = 0; s[k++] = cw[i]; }
    for (int j = 0; j < cw[cA - 1]; j++) s[k++] = 0;
    int L = k;
    for (int i = cA; i < cA + cB; i++) { for (int j = 0; j < g[i]; j++) s[k++] = 0; s[k++] = cw[i]; }
    for (int j = 0; j < cw[cA + cB - 1]; j++) s[k++] = 0;
    if (sget(&seen, enc(s, N, L))) return;
    int lam = on_cycle(s, N, L);
    if (lam) record(s, N, L, lam, wi);
}
static long rec(int *g, int i, int left, int wi) {
    if (i == NG - 1) { g[i] = left; build_test(g, wi); return 1; }
    long c = 0; for (int v = 0; v <= left; v++) { g[i] = v; c += rec(g, i + 1, left - v, wi); } return c;
}
int main(int argc, char **argv) {
    if (argc != 5) { fprintf(stderr, "usage: patsearch WORDFILE N LOG2SEEN OUTFILE\n"); return 1; }
    N = atoi(argv[2]); sinit(&seen, atoi(argv[3])); fo = fopen(argv[4], "w");
    FILE *wf = fopen(argv[1], "r"); char line[512], w[128]; int wi = 0; time_t t0 = time(0);
    while (fgets(line, sizeof line, wf)) {
        if (sscanf(line, "%127s", w) != 1) continue;
        char *sl = strchr(w, '/'); cA = sl - w; cB = strlen(sl + 1);
        for (int i = 0; i < cA; i++) cw[i] = val(w[i]); for (int i = 0; i < cB; i++) cw[cA + i] = val(sl[1 + i]);
        NG = cA + cB; BL = N - NG - cw[cA - 1] - cw[NG - 1];
        long before = nfound, tot = 0;
        if (BL >= 0) {
            // parallel over the first two gaps
            #pragma omp parallel for schedule(dynamic, 1) collapse(2) reduction(+:tot)
            for (int a = 0; a <= BL; a++) for (int b = 0; b <= BL; b++) {
                if (a + b > BL) continue;
                int g[32]; g[0] = a; g[1] = b; tot += rec(g, 2, BL - a - b, wi);
            }
        }
        printf("word %d %s: %ld placements, new cycles %ld (total %ld, seen %lu) %lds\n", wi, w, tot, nfound - before, nfound,
               (unsigned long)seen.used, (long)(time(0) - t0));
        fflush(stdout); wi++;
    }
    fclose(fo); printf("done: %d words, %ld cycles -> %s\n", wi, nfound, argv[4]);
    return 0;
}

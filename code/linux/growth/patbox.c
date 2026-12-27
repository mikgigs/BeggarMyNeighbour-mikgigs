// Box search (patbox): like patsearch, but the gaps are restricted to given value sets (one set per gap, including
// the trailing gap of each hand); all sizes at once. Input lines: "filledword g0 g1 ... " where gi = v or v,v,v.
// Usage: patbox BOXFILE LOG2SEEN OUTFILE     Build: gcc -O3 -march=native -fopenmp -o patbox patbox.c
// Derived from patsearch.c. Original header:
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
// sizes are mixed here, so the size is mixed into the key (odd multiplier: a bijection for each size)
static u128 enc(const uint8_t *s, int n, int L) { u128 k = 0; for (int i = 0; i < n; i++) k = k * 5 + s[i]; k |= ((u128)L << 121); return k * (((u128)0x9E3779B97F4A7C15ULL << 64) | 0xD1B54A32D192ED03ULL) + (u128)(n + 1); }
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

static int cA, cB, cw[32], NG, nv[40], vals[40][64];
static void test_pos(const int *g, int wi) {
    uint8_t s[80]; int k = 0;
    for (int i = 0; i < cA; i++) { for (int j = 0; j < g[i]; j++) s[k++] = 0; s[k++] = cw[i]; }
    for (int j = 0; j < g[cA]; j++) s[k++] = 0;
    int L = k;
    for (int i = 0; i < cB; i++) { for (int j = 0; j < g[cA + 1 + i]; j++) s[k++] = 0; s[k++] = cw[cA + i]; }
    for (int j = 0; j < g[NG - 1]; j++) s[k++] = 0;
    int n = k; if (n > 52 || n % 2) return;
    if (sget(&seen, enc(s, n, L))) return;
    int lam = on_cycle(s, n, L);
    if (lam) record(s, n, L, lam, wi);
}
static int MAXN = 52, minrest[41];   // minrest[i] = least number of blanks the gaps i.. can still add
static long rec(int *g, int i, int wi, int used) {
    if (used + minrest[i] > MAXN) return 0;          // prune: the deck would exceed MAXN cards
    if (i == NG) { test_pos(g, wi); return 1; }
    long c = 0; for (int v = 0; v < nv[i]; v++) { g[i] = vals[i][v]; c += rec(g, i + 1, wi, used + vals[i][v]); } return c;
}
int main(int argc, char **argv) {
    if (argc != 4) { fprintf(stderr, "usage: patbox BOXFILE LOG2SEEN OUTFILE\n"); return 1; }
    sinit(&seen, atoi(argv[2])); fo = fopen(argv[3], "w"); if (getenv("MAXN")) MAXN = atoi(getenv("MAXN"));
    FILE *wf = fopen(argv[1], "r"); static char line[8192]; char w[128]; int wi = 0; time_t t0 = time(0);
    while (fgets(line, sizeof line, wf)) {
        char *tok = strtok(line, " \t\n"); if (!tok) continue; strcpy(w, tok);
        char *sl = strchr(w, '/'); cA = sl - w; cB = strlen(sl + 1);
        for (int i = 0; i < cA; i++) cw[i] = val(w[i]); for (int i = 0; i < cB; i++) cw[cA + i] = val(sl[1 + i]);
        NG = cA + cB + 2; int ok = 1; double box = 1;
        for (int i = 0; i < NG; i++) { tok = strtok(NULL, " \t\n"); if (!tok) { ok = 0; break; }
            nv[i] = 0; for (char *p = strtok_r(tok, ",", &tok); p; p = strtok_r(NULL, ",", &tok)) vals[i][nv[i]++] = atoi(p); box *= nv[i]; }
        if (!ok) { fprintf(stderr, "bad line %d\n", wi); wi++; continue; }
        long before = nfound, tot = 0;
        minrest[NG] = 0; for (int i = NG - 1; i >= 0; i--) { int m = vals[i][0]; for (int v = 1; v < nv[i]; v++) if (vals[i][v] < m) m = vals[i][v]; minrest[i] = minrest[i + 1] + m; }
        int ncourts = cA + cB;
        #pragma omp parallel for schedule(dynamic, 1) collapse(2) reduction(+:tot)
        for (int a = 0; a < nv[0]; a++) for (int b = 0; b < nv[1]; b++) {
            int g[40]; g[0] = vals[0][a]; g[1] = vals[1][b]; tot += rec(g, 2, wi, ncourts + g[0] + g[1]);
        }
        printf("word %d %s: box %.0f, new cycles %ld (total %ld) %lds\n", wi, w, box, nfound - before, nfound, (long)(time(0) - t0));
        fflush(stdout); wi++;
    }
    fclose(fo); printf("done: %d words, %ld cycles\n", wi, nfound); return 0;
}

// Bank-free shrinking: from up to MAXPOS positions of each cycle (KEYFILE), delete one court of each rank listed in DEL
// (any occurrence; DEL may be "-" for none) and then K blanks (one per run); keep the result if it lies on a cycle
// (played out, Brent). Reports per parent cycle whether it has a shrunk cycle; writes distinct shrunk cycles found.
// Usage: shrinkc N DEL K MAXPOS LOG2SEEN OUTFILE KEYFILE     Build: gcc -O3 -march=native -fopenmp -o shrinkc shrinkc.c
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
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
static int hand_ok(const uint8_t *h, int m) { int i = m - 1; while (i >= 0 && !h[i]) i--; return i >= 0 && m - 1 - i == h[i]; }
typedef struct { uint8_t s[64]; int L; } Pos;
static int unroll(const uint8_t *s0, int n, int L0, Pos *out, int cap) {
    G g; gset(&g, s0, n, L0); u128 x = enc(s0, n, L0); int m = 0;
    for (;;) { if (m == cap) return -1; gpos(&g, out[m].s, &out[m].L); m++; if (!gstep(&g)) return -2; if (gkey(&g, n) == x) return m; }
}
#define CAP 400000
static Set seen; static FILE *fo; static const char *DEL; static int K;
static long nfound = 0;
// returns 1 if some shrunk position lies on a cycle (records every distinct cycle found)
static int test(const uint8_t *s, int n, int L, const char *parent) {
    if (L < 1 || L >= n || !hand_ok(s, L) || !hand_ok(s + L, n - L)) return 0;
    u128 k = enc(s, n, L);
    if (sget(&seen, k)) return 1;
    if (!on_cycle(s, n, L)) return 0;
    #pragma omp critical
    {
        if (!sget(&seen, k)) {
            Pos *R = malloc(CAP * sizeof(Pos)); int cc = unroll(s, n, L, R, CAP);
            for (int t = 0; t < cc; t++) sput(&seen, enc(R[t].s, n, R[t].L)); free(R); nfound++;
            char a[80]; for (int x = 0; x < n; x++) a[x] = SYM[s[x]]; a[n] = 0; memmove(a + L + 1, a + L, n + 1 - L); a[L] = '/';
            fprintf(fo, "%s %d %d %s\n", a, n, cc, parent); fflush(fo);
        }
    }
    return 1;
}
static int delb(const uint8_t *s, int n, int L, int k, int from, const char *par, int all) {
    if (k == 0) return test(s, n, L, par);
    int f = 0;
    for (int d = from; d < n; d++) {
        if (s[d] || (d && !s[d - 1] && d != L && d != from)) continue;
        uint8_t s1[64]; memcpy(s1, s, d); memcpy(s1 + d, s + d + 1, n - 1 - d);
        if (delb(s1, n - 1, L - (d < L), k - 1, d, par, all)) { f = 1; if (!all) return 1; }
    }
    return f;
}
static int delc(const uint8_t *s, int n, int L, int ci, const char *par, int all) {
    if (!DEL[ci] || DEL[ci] == '-') return delb(s, n, L, K, 0, par, all);
    int r = val(DEL[ci]), f = 0;
    for (int d = 0; d < n; d++) if (s[d] == r) {
        uint8_t s1[64]; memcpy(s1, s, d); memcpy(s1 + d, s + d + 1, n - 1 - d);
        if (delc(s1, n - 1, L - (d < L), ci + 1, par, all)) { f = 1; if (!all) return 1; }
    }
    return f;
}
static void parse(const char *key, uint8_t *s, int *L, int *n) { const char *sl = strchr(key, '/'); int k = 0;
    for (const char *c = key; c < sl; c++) s[k++] = val(*c); *L = k; for (const char *c = sl + 1; *c; c++) s[k++] = val(*c); *n = k; }
int main(int argc, char **argv) {
    if (argc != 8) { fprintf(stderr, "usage: shrinkc N DEL K MAXPOS LOG2SEEN OUTFILE KEYFILE  (ALL=1 env: collect all shrunk cycles)\n"); return 1; }
    int N = atoi(argv[1]); DEL = argv[2]; K = atoi(argv[3]); int MAXPOS = atoi(argv[4]); sinit(&seen, atoi(argv[5])); fo = fopen(argv[6], "w");
    int all = getenv("ALL") != NULL;
    FILE *pf = fopen(argv[7], "r"); char line[512], kk[256]; long cp = 1024, m = 0; char **v = malloc(cp * sizeof(char *));
    while (fgets(line, sizeof line, pf)) if (sscanf(line, "%255s", kk) == 1) { if (m == cp) { cp *= 2; v = realloc(v, cp * sizeof(char *)); } v[m++] = strdup(kk); }
    long have = 0;
    #pragma omp parallel for schedule(dynamic, 1) reduction(+:have)
    for (long ci = 0; ci < m; ci++) {
        Pos *P = malloc(CAP * sizeof(Pos)); uint8_t s0[64]; int L0, n; parse(v[ci], s0, &L0, &n);
        int c = unroll(s0, n, L0, P, CAP), step = c > MAXPOS ? c / MAXPOS : 1, f = 0;
        for (int j = 0; j < c && j / step < MAXPOS && (all || !f); j += step) f |= delc(P[j].s, n, P[j].L, 0, v[ci], all);
        have += f; free(P);
    }
    fclose(fo);
    printf("%ld cycles of %d cards, delete courts '%s' + %d blanks (up to %d positions): %ld (%.1f%%) have a shrunk cycle; %ld distinct shrunk cycles -> %s\n",
           m, N, DEL, K, MAXPOS, have, 100.0 * have / m, nfound, argv[6]);
    return 0;
}

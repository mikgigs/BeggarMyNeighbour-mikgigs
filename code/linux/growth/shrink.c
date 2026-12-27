// Shrinking test: for each cycle of N cards (bank, or a file of keys), delete K blanks from up to MAXPOS of its
// positions in every way; is the result a position of an (N-K)-card bank cycle? Writes orphans (no parent) and parents.
// Usage: shrink PACK N K MAXPOS LOG2TABLE PREFIX [KEYFILE]     Build: gcc -O3 -march=native -fopenmp -o shrink shrink.c
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
#include <omp.h>

typedef unsigned __int128 u128;
static const char *PACK;
static int val(char c) { switch (c) { case '-': return 0; case 'J': return 1; case 'Q': return 2; case 'K': return 3; case 'A': return 4; } return -1; }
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
typedef struct { uint8_t s[64]; int L; } Pos;
static void posof(const Q *h, int p, uint8_t *s, int *L) { int k = 0;
    for (int i = 0; i < h[p].n; i++) s[k++] = h[p].c[(h[p].hd + i) & 63]; *L = k;
    for (int i = 0; i < h[p ^ 1].n; i++) s[k++] = h[p ^ 1].c[(h[p ^ 1].hd + i) & 63]; }
static int unroll(const char *key, Pos *out, int cap, int *nn) {
    Q h[2]; memset(h, 0, sizeof h); const char *sl = strchr(key, '/');
    for (const char *c = key; c < sl; c++) push(&h[0], val(*c));
    for (const char *c = sl + 1; *c; c++) push(&h[1], val(*c));
    int n = h[0].n + h[1].n, p = 0, m = 0; *nn = n; uint8_t s0[64]; int L0; posof(h, 0, s0, &L0);
    for (;;) { if (m == cap) return -1; posof(h, p, out[m].s, &out[m].L); m++; p = trick(h, p); if (p < 0) return -2;
        uint8_t s[64]; int L; posof(h, p, s, &L); if (L == L0 && !memcmp(s, s0, n)) return m; }
}
static char **loadbank(int n, long *cnt) {
    FILE *f = popen("zcat ./results/cycle_bank/bank_0*.txt.gz", "r");
    char line[512], k[256], pk[64]; int nn; long cap = 1 << 20, m = 0; char **v = malloc(cap * sizeof(char *));
    while (fgets(line, sizeof line, f)) { if (sscanf(line, "%255s %63s %d", k, pk, &nn) != 3) continue;
        if (nn != n || strcmp(pk, PACK)) continue; if (m == cap) { cap *= 2; v = realloc(v, cap * sizeof(char *)); } v[m++] = strdup(k); }
    pclose(f); *cnt = m; return v;
}
static char **loadfile(const char *fn, long *cnt) {
    FILE *f = fopen(fn, "r"); char line[512], k[256]; long cap = 1024, m = 0; char **v = malloc(cap * sizeof(char *));
    while (fgets(line, sizeof line, f)) if (sscanf(line, "%255s", k) == 1) { if (m == cap) { cap *= 2; v = realloc(v, cap * sizeof(char *)); } v[m++] = strdup(k); }
    fclose(f); *cnt = m; return v;
}
static Set T;
static int del_k(const uint8_t *s, int n, int L, int k, int from) {   // delete k blanks at indices >= from (one per run)
    if (k == 0) return L >= 1 && L < n && sget(&T, enc(s, n, L));
    for (int d = from; d < n; d++) {
        if (s[d] || (d && !s[d - 1] && d != L && d != from)) continue;
        uint8_t s1[64]; memcpy(s1, s, d); memcpy(s1 + d, s + d + 1, n - 1 - d);
        if (del_k(s1, n - 1, L - (d < L), k - 1, d)) return 1;
    }
    return 0;
}
#define CAP 400000
int main(int argc, char **argv) {
    if (argc < 7) { fprintf(stderr, "usage: shrink PACK N K MAXPOS LOG2TABLE PREFIX [KEYFILE]\n"); return 1; }
    PACK = argv[1]; int N = atoi(argv[2]), K = atoi(argv[3]), MAXPOS = atoi(argv[4]), lg = atoi(argv[5]);
    sinit(&T, lg);
    { long m; char **v = loadbank(N - K, &m); Pos *P = malloc(CAP * sizeof(Pos)); long tot = 0; int n;
      for (long i = 0; i < m; i++) { int c = unroll(v[i], P, CAP, &n); for (int j = 0; j < c; j++) sput(&T, enc(P[j].s, n, P[j].L)); if (c > 0) tot += c; free(v[i]); }
      printf("bank %d cards: %ld cycles, %ld positions\n", N - K, m, tot); fflush(stdout); }
    long m; char **v = argc > 7 ? loadfile(argv[7], &m) : loadbank(N, &m);
    char fn[256]; snprintf(fn, sizeof fn, "%s_orphans.txt", argv[6]); FILE *fo = fopen(fn, "w");
    long have = 0;
    #pragma omp parallel for schedule(dynamic, 8) reduction(+:have)
    for (long ci = 0; ci < m; ci++) {
        Pos *P = malloc(CAP * sizeof(Pos)); int n; int c = unroll(v[ci], P, CAP, &n), f = 0;
        int step = c > MAXPOS ? c / MAXPOS : 1;
        for (int j = 0; j < c && !f && j / step < MAXPOS; j += step) f = del_k(P[j].s, n, P[j].L, K, 0);
        have += f;
        if (!f) {
            #pragma omp critical
            fprintf(fo, "%s\n", v[ci]);
        }
        free(P);
    }
    fclose(fo);
    printf("%ld cycles of %d cards: %ld (%.1f%%) have a parent of %d cards (%d blanks deleted, up to %d positions each); %ld orphans -> %s\n",
           m, N, have, 100.0 * have / m, N - K, K, MAXPOS, m - have, fn);
    return 0;
}

// Same-size moves at N cards (insert5): one move (MODE 0 blank move, 3 court move, 4 court/blank swap, 5 court/court swap,
// 9 = all four) or two moves (MODE 10+: two of all four). Old header follows.
// Growth search: insert 2 blanks into positions of every bank cycle of N cards, play the result, keep it if it lies on
// a cycle; compare with the bank cycles of N+2 cards. Positions are stored mover's hand first (player symmetry).
// Usage: insert PACK N MAXPOS LOG2TABLE OUTFILE   (MAXPOS = positions used per parent cycle, spread over the cycle)
// Build: gcc -O3 -march=native -fopenmp -o insert insert.c
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
#include <omp.h>

typedef unsigned __int128 u128;
static const char *PACK;
static int val(char c) { switch (c) { case '-': return 0; case 'J': return 1; case 'Q': return 2; case 'K': return 3; case 'A': return 4; } return -1; }
static const char SYM[] = "-JQKA";

static u128 enc(const uint8_t *s, int n, int L) {      // base 5, works up to 52 cards; L >= 1 keeps it non-zero
    u128 k = 0;
    for (int i = 0; i < n; i++) k = k * 5 + s[i];
    return k | ((u128)L << 121);
}

typedef struct { u128 *t; uint64_t mask, used; } Set;
static uint64_t hh(u128 k) { uint64_t a = (uint64_t)k, b = (uint64_t)(k >> 64); uint64_t x = a * 0x9E3779B97F4A7C15ULL ^ (b + 0x632BE59BD9B4E019ULL) * 0xC2B2AE3D27D4EB4FULL; x ^= x >> 29; return x; }
static void sinit(Set *S, int lg) { S->mask = (1ULL << lg) - 1; S->used = 0; S->t = calloc(S->mask + 1, sizeof(u128)); if (!S->t) { fprintf(stderr, "no memory\n"); exit(1); } }
static void sput(Set *S, u128 k) {
    uint64_t i = hh(k) & S->mask;
    while (S->t[i]) { if (S->t[i] == k) return; i = (i + 1) & S->mask; }
    S->t[i] = k; S->used++;
    if (S->used * 10 > (S->mask + 1) * 8) { fprintf(stderr, "table full\n"); exit(2); }
}
static int sget(const Set *S, u128 k) {
    uint64_t i = hh(k) & S->mask;
    while (S->t[i]) { if (S->t[i] == k) return 1; i = (i + 1) & S->mask; }
    return 0;
}

typedef struct { uint8_t c[64]; int hd, n; } Q;
static inline int pop(Q *q) { int v = q->c[q->hd]; q->hd = (q->hd + 1) & 63; q->n--; return v; }
static inline void push(Q *q, int v) { q->c[(q->hd + q->n) & 63] = v; q->n++; }
static int trick(Q *h, int p) {
    uint8_t pile[64]; int np = 0, battle = 0, to_play = 1;
    while (to_play > 0) {
        if (!h[p].n) return -1;
        int c = pop(&h[p]); pile[np++] = c;
        if (c == 0) { if (battle) to_play--; else p ^= 1; }
        else { battle = 1; to_play = c; p ^= 1; }
    }
    p ^= 1;
    for (int i = 0; i < np; i++) push(&h[p], pile[i]);
    if (!h[0].n || !h[1].n) return -1;
    return p;
}
typedef struct { Q h[2]; int p; } G;
static void gset(G *g, const uint8_t *s, int n, int L) { memset(g, 0, sizeof *g); for (int i = 0; i < L; i++) push(&g->h[0], s[i]); for (int i = L; i < n; i++) push(&g->h[1], s[i]); g->p = 0; }
static void gpos(const G *g, uint8_t *s, int *L) {
    int k = 0, p = g->p;
    for (int i = 0; i < g->h[p].n; i++) s[k++] = g->h[p].c[(g->h[p].hd + i) & 63];
    *L = k;
    for (int i = 0; i < g->h[p ^ 1].n; i++) s[k++] = g->h[p ^ 1].c[(g->h[p ^ 1].hd + i) & 63];
}
static u128 gkey(const G *g, int n) { uint8_t s[64]; int L; gpos(g, s, &L); return enc(s, n, L); }
static int gstep(G *g) { int p = trick(g->h, g->p); if (p < 0) return 0; g->p = p; return 1; }

#define CAPSTEPS 200000
// is the position on a cycle (of the game up to swapping the players)? returns the period in tricks, 0 if not
static int on_cycle(const uint8_t *s, int n, int L) {
    G hare; gset(&hare, s, n, L);
    u128 tort = enc(s, n, L); int power = 1, lam = 1, steps = 0;
    if (!gstep(&hare)) return 0;
    u128 hk = gkey(&hare, n);
    while (hk != tort) {
        if (power == lam) { tort = hk; power *= 2; lam = 0; }
        if (!gstep(&hare)) return 0;
        hk = gkey(&hare, n); lam++;
        if (++steps > CAPSTEPS) return 0;
    }
    G g; gset(&g, s, n, L); u128 x = enc(s, n, L);
    for (int i = 0; i < lam; i++) gstep(&g);
    return gkey(&g, n) == x ? lam : 0;
}
static int hand_ok(const uint8_t *h, int m) {           // pile-tail lemma: last court followed by exactly pen blanks
    int i = m - 1; while (i >= 0 && !h[i]) i--;
    return i >= 0 && m - 1 - i == h[i];
}

typedef struct { uint8_t s[64]; int L; } Pos;
static int unroll(const uint8_t *s0, int n, int L0, Pos *out, int cap) {
    G g; gset(&g, s0, n, L0); u128 x = enc(s0, n, L0); int m = 0;
    for (;;) {
        if (m == cap) return -1;
        gpos(&g, out[m].s, &out[m].L); m++;
        if (!gstep(&g)) return -2;
        if (gkey(&g, n) == x) return m;
    }
}
static char **load(int n, long *cnt) {
    FILE *f = popen("zcat ./results/cycle_bank/bank_0*.txt.gz", "r");
    char line[512], k[256], pk[64]; int nn; long cap = 1 << 20, m = 0; char **v = malloc(cap * sizeof(char *));
    while (fgets(line, sizeof line, f)) {
        if (sscanf(line, "%255s %63s %d", k, pk, &nn) != 3) continue;
        if (nn != n || strcmp(pk, PACK)) continue;
        if (m == cap) { cap *= 2; v = realloc(v, cap * sizeof(char *)); }
        v[m++] = strdup(k);
    }
    pclose(f); *cnt = m; return v;
}
static void parse(const char *key, uint8_t *s, int *L, int *n) {
    const char *sl = strchr(key, '/'); int k = 0;
    for (const char *c = key; c < sl; c++) s[k++] = val(*c);
    *L = k; for (const char *c = sl + 1; *c; c++) s[k++] = val(*c);
    *n = k;
}
// insert a blank into hand 0 (index 0..L) or hand 1 (index 0..n-L)
static void ins(const uint8_t *s, int n, int L, int hand, int idx, uint8_t *o, int *Lo) {
    int at = hand == 0 ? idx : L + idx;
    memcpy(o, s, at); o[at] = 0; memcpy(o + at + 1, s + at, n - at); *Lo = L + (hand == 0);
}

#define CAP 400000
typedef struct { const char *parent; } Ctx;
static Set bank, seen; static FILE *fo; static int M;
static long tried = 0, filt = 0, hits = 0, known = 0, fresh = 0;
static void test(const uint8_t *s2, int L2, const char *parent) {
    #pragma omp atomic
    tried++;
    if (!hand_ok(s2, L2) || !hand_ok(s2 + L2, M - L2)) return;
    #pragma omp atomic
    filt++;
    u128 k = enc(s2, M, L2);
    if (sget(&seen, k) || sget(&bank, k)) return;
    int per = on_cycle(s2, M, L2);
    if (!per) return;
    #pragma omp atomic
    hits++;
    #pragma omp critical
    {
        if (!sget(&seen, k)) {
            Pos *R = malloc(CAP * sizeof(Pos)); int cc = unroll(s2, M, L2, R, CAP);
            for (int t = 0; t < cc; t++) sput(&seen, enc(R[t].s, M, R[t].L));
            free(R);
            fresh++;
            char a[80]; int x; for (x = 0; x < M; x++) a[x] = SYM[s2[x]]; a[M] = 0;
            memmove(a + L2 + 1, a + L2, M + 1 - L2); a[L2] = '/';
            fprintf(fo, "%s NEW %d %s\n", a, cc, parent); fflush(fo);
        }
    }
}
// all one-move neighbours of (s, L) at size n; calls f
typedef void (*Fn)(const uint8_t *, int, void *);
static void neigh(const uint8_t *s, int n, int L, int which, Fn f, void *ctx) {
    uint8_t s1[64], s2[64];
    if (which & 1) for (int d = 0; d < n; d++) {               // move one blank
        if (s[d] || (d && !s[d - 1] && d != L)) continue;
        int L1 = L - (d < L); memcpy(s1, s, d); memcpy(s1 + d, s + d + 1, n - 1 - d);
        if (L1 < 1 || L1 > n - 2) continue;
        for (int h2 = 0; h2 < 2; h2++) for (int i2 = 0; i2 <= (h2 ? n - 1 - L1 : L1); i2++) {
            int a2 = h2 ? L1 + i2 : i2; if (i2 > 0 && s1[a2 - 1] == 0) continue;
            int L2; ins(s1, n - 1, L1, h2, i2, s2, &L2);
            if (L2 == L && !memcmp(s2, s, n)) continue;
            f(s2, L2, ctx);
        }
    }
    if (which & 2) for (int d = 0; d < n; d++) {               // move one court
        if (!s[d]) continue;
        int L1 = L - (d < L); memcpy(s1, s, d); memcpy(s1 + d, s + d + 1, n - 1 - d);
        if (L1 < 1 || L1 > n - 2) continue;
        for (int at = 0; at <= n - 1; at++) for (int side = 0; side < 2; side++) {
            if (side && at != L1) continue;
            memcpy(s2, s1, at); s2[at] = s[d]; memcpy(s2 + at + 1, s1 + at, n - 1 - at);
            int L2 = L1 + (at < L1 || (at == L1 && !side));
            if (L2 == L && !memcmp(s2, s, n)) continue;
            f(s2, L2, ctx);
        }
    }
    if (which & 4) for (int d = 0; d < n; d++) if (s[d]) for (int e = 0; e < n; e++) if (!s[e]) {   // court <-> blank
        memcpy(s2, s, n); s2[e] = s[d]; s2[d] = 0; f(s2, L, ctx);
    }
    if (which & 8) for (int d = 0; d < n; d++) if (s[d]) for (int e = d + 1; e < n; e++) if (s[e] && s[e] != s[d]) {  // court <-> court
        memcpy(s2, s, n); s2[e] = s[d]; s2[d] = s[e]; f(s2, L, ctx);
    }
}
static int WHICH, INS;
static void f_test(const uint8_t *s2, int L2, void *ctx) { test(s2, L2, (const char *)ctx); }
// insert k blanks (one per run, in non-decreasing slot order) into (s, n, L); calls test at size n + k
static int CHX = 0, CHY = 0;   // WHICH 3xy: change one court of rank x into rank y (1 J, 2 Q, 3 K, 4 A), same size
static int CRT = 0;   // court to insert first (WHICH 2xy: court x=1..4 plus y blanks)
static void insk(const uint8_t *s, int n, int L, int k, int from, const char *parent);
static void insc(const uint8_t *s, int n, int L, const char *parent) {
    uint8_t o[64];
    for (int at = 0; at <= n; at++) for (int side = 0; side < 2; side++) {
        if (side && at != L) continue;
        memcpy(o, s, at); o[at] = CRT; memcpy(o + at + 1, s + at, n - at);
        insk(o, n + 1, L + (at < L || (at == L && side)), INS, 0, parent);
    }
}
static void insk(const uint8_t *s, int n, int L, int k, int from, const char *parent) {
    if (k == 0) { test(s, L, parent); return; }
    uint8_t o[64];
    for (int at = from; at <= n; at++) for (int side = 0; side < 2; side++) {     // side: at == L may go to either hand
        if (side && at != L) continue;
        if (at > 0 && s[at - 1] == 0 && at != L && at != from) continue;        // first slot of a blank run only
        memcpy(o, s, at); o[at] = 0; memcpy(o + at + 1, s + at, n - at);
        int Lo = L + (at < L || (at == L && side));
        insk(o, n + 1, Lo, k - 1, at, parent);
    }
}
static void f_second(const uint8_t *s1, int L1, void *ctx) { neigh(s1, M, L1, WHICH, f_test, ctx); }

int main(int argc, char **argv) {
    if (argc != 9) { fprintf(stderr, "usage: insert5 WHICH STEPS PACK N MAXPOS LOG2TABLE OUTFILE PARENTS  (WHICH bits: 1 blank move, 2 court move, 4 court/blank, 8 court/court)\n"); return 1; }
    WHICH = atoi(argv[1]); if (WHICH >= 300) { CHX = (WHICH / 10) % 10; CHY = WHICH % 10; WHICH = 0; }
    INS = WHICH >= 200 ? WHICH % 10 : WHICH >= 100 ? WHICH - 100 : 0; CRT = WHICH >= 200 ? (WHICH / 10) % 10 : 0; int STEPS = atoi(argv[2]); PACK = argv[3]; M = atoi(argv[4]); int MAXPOS = atoi(argv[5]), lg = atoi(argv[6]);
    fo = fopen(argv[7], "w");
    sinit(&bank, lg); sinit(&seen, lg - 2);
    { long m; char **v = load(M, &m); Pos *P = malloc(CAP * sizeof(Pos)); long tot = 0;
      for (long i = 0; i < m; i++) { uint8_t s[64]; int L, n; parse(v[i], s, &L, &n); int c = unroll(s, n, L, P, CAP);
        for (int j = 0; j < c; j++) sput(&bank, enc(P[j].s, n, P[j].L)); tot += c > 0 ? c : 0; free(v[i]); }
      free(v); free(P); fprintf(stderr, "bank %d cards: %ld cycles, %ld positions\n", M, m, tot); }
    FILE *pf = fopen(argv[8], "r"); char line[512], k[256]; long cp = 1024, m = 0; char **v = malloc(cp * sizeof(char *));
    while (fgets(line, sizeof line, pf)) if (sscanf(line, "%255s", k) == 1) { if (m == cp) { cp *= 2; v = realloc(v, cp * sizeof(char *)); } v[m++] = strdup(k); }
    fclose(pf);
    long done = 0;
    #pragma omp parallel for schedule(dynamic, 1)
    for (long ci = 0; ci < m; ci++) {
        Pos *P = malloc(CAP * sizeof(Pos)); uint8_t s0[64]; int L0, n; parse(v[ci], s0, &L0, &n);
        int c = unroll(s0, n, L0, P, CAP);
        int step = c > MAXPOS ? c / MAXPOS : 1;
        for (int j = 0; j < c && j / step < MAXPOS; j += step)
            if (CHX) { for (int i = 0; i < M; i++) if (P[j].s[i] == CHX) { uint8_t s2[64]; memcpy(s2, P[j].s, M); s2[i] = CHY; test(s2, P[j].L, v[ci]); } }
            else if (CRT) insc(P[j].s, n, P[j].L, v[ci]); else if (INS) insk(P[j].s, n, P[j].L, INS, 0, v[ci]); else neigh(P[j].s, M, P[j].L, WHICH, STEPS == 2 ? f_second : f_test, v[ci]);
        free(P);
        #pragma omp critical
        { done++; fprintf(stderr, "%ld / %ld parents; tried %ld, cycle hits %ld, new %ld\n", done, m, tried, hits, fresh); }
    }
    fclose(fo);
    printf("WHICH %d STEPS %d from %ld parents (%d positions max each): tried %ld, pass filter %ld, cycle hits %ld, NEW cycles %ld\n",
           WHICH, STEPS, m, MAXPOS, tried, filt, hits, fresh);
    return 0;
}

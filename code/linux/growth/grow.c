// Growth test on the full pack: does a cycle of N cards come from a cycle of N-2 (or N-1) cards by inserting blanks?
// All trick-boundary positions of every bank cycle of N-2 and N-1 cards go into hash sets (mover's hand first).
// For every N-card bank cycle, every position, every way to delete 2 blanks (resp. 1): is the result a stored position?
// Usage: grow PACK N LOG2TABLE        Build: gcc -O3 -march=native -fopenmp -o grow grow.c
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
#include <omp.h>

typedef unsigned __int128 u128;
static const char *PACK; static int NN;

static int val(char c) { switch (c) { case '-': return 0; case 'J': return 1; case 'Q': return 2; case 'K': return 3; case 'A': return 4; } return -1; }
static const char SYM[] = "-JQKA";

// position: cards s[0..n-1], first hand s[0..L-1] (the mover), second s[L..n-1]
static u128 enc(const uint8_t *s, int n, int L) {
    u128 k = 0;
    for (int i = 0; i < n; i++) k |= (u128)s[i] << (3 * i);
    k |= (u128)L << 112; k |= (u128)1 << 127;
    return k;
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

// ---- simulator: queues ----
typedef struct { uint8_t c[64]; int hd, n; } Q;
static inline int pop(Q *q) { int v = q->c[q->hd]; q->hd = (q->hd + 1) & 63; q->n--; return v; }
static inline void push(Q *q, int v) { q->c[(q->hd + q->n) & 63] = v; q->n++; }
static int trick(Q *h, int p) {          // returns the next mover, -1 if the game ends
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
static void posof(const Q *h, int p, uint8_t *s, int *L) {   // mover's hand first
    int k = 0;
    for (int i = 0; i < h[p].n; i++) s[k++] = h[p].c[(h[p].hd + i) & 63];
    *L = k;
    for (int i = 0; i < h[p ^ 1].n; i++) s[k++] = h[p ^ 1].c[(h[p ^ 1].hd + i) & 63];
}
// unroll a cycle from its key (mover = first hand); calls f on every position; returns the number of positions
typedef struct { uint8_t s[64]; int L; } Pos;
static int unroll(const char *key, Pos *out, int cap) {
    Q h[2]; memset(h, 0, sizeof h);
    const char *sl = strchr(key, '/');
    for (const char *c = key; c < sl; c++) push(&h[0], val(*c));
    for (const char *c = sl + 1; *c; c++) push(&h[1], val(*c));
    int n = h[0].n + h[1].n, p = 0, m = 0;
    uint8_t s0[64]; int L0; posof(h, 0, s0, &L0);
    for (;;) {
        if (m == cap) return -1;
        posof(h, p, out[m].s, &out[m].L); m++;
        p = trick(h, p);
        if (p < 0) return -2;
        if (p == 0 && h[0].n == L0) {
            uint8_t s[64]; int L; posof(h, 0, s, &L);
            if (!memcmp(s, s0, n)) return m;
        }
    }
}

static char **load(int n, long *cnt) {
    char cmd[512]; snprintf(cmd, sizeof cmd, "zcat ./results/cycle_bank/bank_0*.txt.gz");
    FILE *f = popen(cmd, "r"); char line[512], k[256], pk[64]; int nn;
    long cap = 1 << 20, m = 0; char **v = malloc(cap * sizeof(char *));
    while (fgets(line, sizeof line, f)) {
        if (sscanf(line, "%255s %63s %d", k, pk, &nn) != 3) continue;
        if (nn != n || strcmp(pk, PACK)) continue;
        if (m == cap) { cap *= 2; v = realloc(v, cap * sizeof(char *)); }
        v[m++] = strdup(k);
    }
    pclose(f); *cnt = m; return v;
}

#define CAP 200000
static void fill(Set *S, int n) {
    long m; char **v = load(n, &m); long tot = 0, bad = 0;
    Pos *P = malloc(CAP * sizeof(Pos));
    for (long i = 0; i < m; i++) {
        int c = unroll(v[i], P, CAP);
        if (c < 0) { bad++; continue; }
        for (int j = 0; j < c; j++) sput(S, enc(P[j].s, n, P[j].L));
        tot += c; free(v[i]);
    }
    free(v); free(P);
    printf("%d cards: %ld bank cycles, %ld positions stored (%llu distinct), %ld not unrolled\n", n, m, tot, (unsigned long long)S->used, bad);
    fflush(stdout);
}

static int del(const uint8_t *s, int n, int L, int i, uint8_t *o, int *Lo) {   // delete card i
    memcpy(o, s, i); memcpy(o + i, s + i + 1, n - 1 - i); *Lo = L - (i < L);
    return *Lo > 0 && *Lo < n - 1;
}

int main(int argc, char **argv) {
    if (argc != 4) { fprintf(stderr, "usage: grow PACK N LOG2TABLE\n"); return 1; }
    PACK = argv[1]; NN = atoi(argv[2]); int lg = atoi(argv[3]);
    Set S2, S1; sinit(&S2, lg); sinit(&S1, lg);
    fill(&S2, NN - 2); fill(&S1, NN - 1);
    long m; char **v = load(NN, &m);
    long have2 = 0, have1 = 0, tot = 0, adj = 0, same = 0, split = 0, bad = 0, done = 0;
    long hit_states2 = 0;                 // positions (over all cycles) with a 2-blank parent
    FILE *fo = fopen("parents.txt", "w"), *fn = fopen("orphans.txt", "w");
    #pragma omp parallel for schedule(dynamic, 64) reduction(+:have2,have1,tot,adj,same,split,bad,hit_states2)
    for (long ci = 0; ci < m; ci++) {
        Pos *P = malloc(CAP * sizeof(Pos));
        int c = unroll(v[ci], P, CAP);
        if (c < 0) { bad++; free(P); continue; }
        tot += c;
        int f2 = 0, f1 = 0; char ex[300] = "";
        for (int j = 0; j < c; j++) {
            const uint8_t *s = P[j].s; int L = P[j].L, any2 = 0;
            for (int i = 0; i < NN; i++) {
                if (s[i] || (i && !s[i - 1] && i != L)) continue;      // first blank of each run (hands separate)
                uint8_t s1[64]; int L1;
                if (!del(s, NN, L, i, s1, &L1)) continue;
                if (!f1 && sget(&S1, enc(s1, NN - 1, L1))) f1 = 1;
                for (int k = 0; k < NN - 1; k++) {
                    if (s1[k] || (k && !s1[k - 1] && k != L1)) continue;
                    uint8_t s2[64]; int L2;
                    if (!del(s1, NN - 1, L1, k, s2, &L2)) continue;
                    if (sget(&S2, enc(s2, NN - 2, L2))) {
                        any2 = 1;
                        if (!f2) {
                            f2 = 1;
                            int ko = k < i ? k : k + 1;       // position of the second blank in s
                            if (ko == i + 1 || ko + 1 == i) adj++;
                            if ((i < L) == (ko < L)) same++; else split++;
                            char a[64], b[64]; int x;
                            for (x = 0; x < NN - 2; x++) a[x] = SYM[s2[x]];
                            a[NN - 2] = 0; memmove(a + L2 + 1, a + L2, NN - 1 - L2); a[L2] = '/';
                            for (x = 0; x < NN; x++) b[x] = SYM[s[x]];
                            b[NN] = 0; memmove(b + L + 1, b + L, NN + 1 - L); b[L] = '/';
                            snprintf(ex, sizeof ex, "%s %s del %d %d", b, a, i, ko);
                        }
                    }
                }
            }
            hit_states2 += any2;
        }
        have2 += f2; have1 += f1;
        #pragma omp critical
        {
            if (f2) fprintf(fo, "%s %s\n", v[ci], ex); else fprintf(fn, "%s\n", v[ci]);
            if (++done % 50000 == 0) { fprintf(stderr, "%ld / %ld cycles\n", done, m); }
        }
        free(P);
    }
    fclose(fo); fclose(fn);
    printf("%d cards: %ld bank cycles, %ld positions, %ld not unrolled\n", NN, m, tot, bad);
    printf("cycles with a parent of %d cards (2 blanks deleted): %ld (%.1f%%); first hit: adjacent blanks %ld, same hand %ld, one per hand %ld\n",
           NN - 2, have2, 100.0 * have2 / m, adj, same, split);
    printf("positions with a 2-blank parent: %ld of %ld (%.1f%%)\n", hit_states2, tot, 100.0 * hit_states2 / tot);
    printf("cycles with a parent of %d cards (1 blank deleted): %ld (%.1f%%)\n", NN - 1, have1, 100.0 * have1 / m);
    return 0;
}

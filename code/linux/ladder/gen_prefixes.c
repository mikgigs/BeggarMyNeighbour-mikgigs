// C/OpenMP port of gen_prefixes.py + squeeze.judge (minhand mode), same arguments and identical output.
// Live big-hand prefixes for one minimal-hand part (LEMMAS_LINUX.md, Lemma 5 extended): DFS over prefixes up to DEPTH cards,
// dropping every prefix that is provably dead. Output: first line 'N PACK SMALL TAIL L DEPTH', then one live prefix
// per line, sorted (byte order, as Python's sort). Usage: gen_prefixes N PACK SMALL TAIL DEPTH OUT
// Build: gcc -O3 -march=native -fopenmp -o gen_prefixes gen_prefixes.c
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <omp.h>

static const char SYM[5] = {'-', 'J', 'Q', 'K', 'A'};
static int pen_of(char c) { return c == 'J' ? 1 : c == 'Q' ? 2 : c == 'K' ? 3 : c == 'A' ? 4 : 0; }
static const char *S; static int m;

enum { DEAD, NEED, OPEN };
#define QN 256
// judge(S, p, minhand=True): big hand = p + UNKNOWN (0), small hand = S; big hand leads
static int judge(const char *p, int lp) {
    char h0[QN], h1[QN]; int a0 = 0, n0 = 0, a1 = 0, n1 = 0;
    for (int i = 0; i < lp; i++) h0[n0++] = p[i];
    h0[n0++] = 0;                                   // None: the unknown rest of the big hand
    for (int i = 0; i < m; i++) h1[n1++] = S[i];
    int mover = 0;
    char pile[QN];
    for (int t = 0; t < 300; t++) {
        int np = 0, owed = 1, pay = 0;
        while (owed > 0) {
            char c;
            if (mover == 0) { if (!n0) return NEED; c = h0[a0 % QN]; a0++; n0--; }
            else            { if (!n1) return DEAD; c = h1[a1 % QN]; a1++; n1--; }
            if (c == 0) return NEED;
            pile[np++] = c;
            int pc = pen_of(c);
            if (pc) { owed = pc; pay = 1; mover ^= 1; }
            else if (pay) owed--;
            else mover ^= 1;
        }
        mover ^= 1;
        if (mover == 0) { for (int i = 0; i < np; i++) { h0[(a0 + n0) % QN] = pile[i]; n0++; } }
        else            { for (int i = 0; i < np; i++) { h1[(a1 + n1) % QN] = pile[i]; n1++; } }
        if (n0 > QN - 64 || n1 > QN - 64) return OPEN;   // cannot happen for N <= 52; safety
        if (!n1) return DEAD;
        int court = 0; for (int i = 0; i < n1; i++) if (pen_of(h1[(a1 + i) % QN])) { court = 1; break; }
        if (!court) return DEAD;
        if (n1 < m) return DEAD;
    }
    return OPEN;
}

typedef struct { char **v; size_t n, cap; } Vec;
static void push(Vec *x, const char *s, int len) {
    if (x->n == x->cap) { x->cap = x->cap ? 2 * x->cap : 1024; x->v = realloc(x->v, x->cap * sizeof(char *)); }
    char *c = malloc(len + 1); memcpy(c, s, len); c[len] = 0; x->v[x->n++] = c;
}
static int D;
static void dfs(char *p, int lp, int *cnt, Vec *out) {
    if (lp) {
        int r = judge(p, lp);
        if (r == DEAD) return;
        if (r == OPEN || lp >= D) { push(out, p, lp); return; }
    }
    for (int s = 0; s < 5; s++) if (cnt[s]) { cnt[s]--; p[lp] = SYM[s]; dfs(p, lp + 1, cnt, out); cnt[s]++; }
}
static int cmp(const void *a, const void *b) { return strcmp(*(char *const *)a, *(char *const *)b); }

int main(int argc, char **argv) {
    if (argc != 7) { fprintf(stderr, "usage: N PACK SMALL TAIL DEPTH OUT\n"); return 1; }
    int N = atoi(argv[1]); const char *pack = argv[2]; S = argv[3]; const char *T = argv[4]; D = atoi(argv[5]);
    m = strlen(S);
    int cnt[5] = {0};
    for (const char *c = pack; *c; c++) for (int s = 1; s < 5; s++) if (*c == SYM[s]) cnt[s]++;
    for (const char *c = S; *c; c++) for (int s = 1; s < 5; s++) if (*c == SYM[s]) cnt[s]--;
    for (const char *c = T; *c; c++) for (int s = 1; s < 5; s++) if (*c == SYM[s]) cnt[s]--;
    int L = N - m - (int)strlen(T); cnt[0] = L - cnt[1] - cnt[2] - cnt[3] - cnt[4];
    for (int s = 0; s < 5; s++) if (cnt[s] < 0) { printf("impossible\n"); return 0; }
    if (D > L) D = L;
    // tasks: all prefixes of length 2 (or 1 if D == 1); prefixes of length 1 that are already decided handled first
    Vec out = {0};
    char t1[25][3]; int nt = 0;
    for (int s1 = 0; s1 < 5; s1++) if (cnt[s1]) {
        char p[2] = {SYM[s1], 0}; int r = judge(p, 1);
        if (r == DEAD) continue;
        if (r == OPEN || 1 >= D) { push(&out, p, 1); continue; }
        for (int s2 = 0; s2 < 5; s2++) if (cnt[s2] - (s2 == s1)) { t1[nt][0] = SYM[s1]; t1[nt][1] = SYM[s2]; t1[nt][2] = 0; nt++; }
    }
    Vec *loc = calloc(nt, sizeof(Vec));
    #pragma omp parallel for schedule(dynamic, 1)
    for (int k = 0; k < nt; k++) {
        int c[5]; memcpy(c, cnt, sizeof c);
        char p[64];
        for (int i = 0; i < 2; i++) { p[i] = t1[k][i]; for (int s = 0; s < 5; s++) if (SYM[s] == p[i]) c[s]--; }
        dfs(p, 2, c, &loc[k]);
    }
    for (int k = 0; k < nt; k++) for (size_t i = 0; i < loc[k].n; i++) {
        if (out.n == out.cap) { out.cap = out.cap ? 2 * out.cap : 1024; out.v = realloc(out.v, out.cap * sizeof(char *)); }
        out.v[out.n++] = loc[k].v[i];
    }
    qsort(out.v, out.n, sizeof(char *), cmp);
    FILE *f = fopen(argv[6], "w");
    fprintf(f, "%d %s %s %s %d %d\n", N, pack, S, T, L, D);
    for (size_t i = 0; i < out.n; i++) fprintf(f, "%s\n", out.v[i]);
    fclose(f);
    printf("%s/%s N=%d: %zu live prefixes (depth %d)\n", S, T, N, out.n, D);
    return 0;
}

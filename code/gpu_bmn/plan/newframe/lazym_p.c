/* lazym_p (2026-12-26): lazym.c + live progress (every 2^27 nodes and per first branch), unbuffered H lines. */
/* Lazy spacing search over MANY court words at once (idea 2: words with the same beginning share the search).
   Words (* = free court, searched as A with the T3 stop) are read from a file, one per line. A hand holds a marker U
   where its unread part starts; when play reaches U the search branches on (a) the hand ends there (U -> penalty of
   its last court in blanks) or (b) the next court c with gap g, keeping only the words consistent with what has been
   revealed (a bitset). A branch dies when the game ends, a free card wins a trick (T3), the blank budget is exceeded
   or no word is consistent. Once both hands are fully revealed exactly one word is left: usual on-cycle test.
   Usage: lazym N WORDFILE   (stdout "H <word> A/B" per hit; stderr counts). Build: gcc -O3 -fopenmp -o lazym lazym.c */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
#include <omp.h>
#define FREE 0x80
#define UMARK 'U'
#define MAXL 160
#define MAXW 1024
#define WB (MAXW / 64)
typedef struct { unsigned char c[2][MAXL]; int n[2]; int p; int rd[2]; int ended[2]; int rem; int bl;
                 uint64_t m[WB]; unsigned char last[2]; } S;
static int N, NW; static unsigned char W[MAXW][2][20]; static int WL[MAXW][2]; static char WS[MAXW][40];
static double T0; static int TOPDONE = 0, TOPN = 0; static long hits = 0, nodes = 0, full = 0, dead = 0, uloops = 0;
static inline int pen(unsigned char c) { c &= 0x7f; return c == 'J' ? 1 : c == 'Q' ? 2 : c == 'K' ? 3 : c == 'A' ? 4 : 0; }
static int trick(S *s, int *uh) {
    unsigned char pile[MAXL]; int np = 0, battle = 0, tp = 1, p = s->p; unsigned char last = 0; int pos[2] = {0, 0};
    while (tp > 0) {
        if (pos[p] >= s->n[p]) return 1;
        unsigned char c = s->c[p][pos[p]];
        if (c == UMARK) { *uh = p; return 3; }
        pos[p]++; pile[np++] = c;
        if ((c & 0x7f) == '-') { if (battle) tp--; else p ^= 1; }
        else { battle = 1; tp = pen(c); last = c; p ^= 1; }
    }
    p ^= 1;
    for (int h = 0; h < 2; h++) { memmove(s->c[h], s->c[h] + pos[h], s->n[h] - pos[h]); s->n[h] -= pos[h]; }
    memcpy(s->c[p] + s->n[p], pile, np); s->n[p] += np; s->p = p;
    return (last & FREE) ? 2 : 0;
}
static int eqpos(S *a, S *b) {
    if (a->p != b->p || a->n[0] != b->n[0] || a->n[1] != b->n[1]) return 0;
    for (int h = 0; h < 2; h++) for (int i = 0; i < a->n[h]; i++) if ((a->c[h][i] & 0x7f) != (b->c[h][i] & 0x7f)) return 0;
    return 1;
}
static int gaps[2][20];   /* per thread copy kept in S would be bigger; store gaps in the state instead */
typedef struct { S s; int g[2][20]; } T;
static void replace_u(S *s, int h, int pos, const unsigned char *ins, int k) {
    memmove(s->c[h] + pos + k, s->c[h] + pos + 1, s->n[h] - pos - 1); memcpy(s->c[h] + pos, ins, k); s->n[h] += k - 1;
}
static int only_word(S *s) { int w = -1; for (int i = 0; i < NW; i++) if (s->m[i >> 6] >> (i & 63) & 1) { if (w >= 0) return -2; w = i; } return w; }
static void finish(T *x, long t) {
    S *s = &x->s; int w = only_word(s); if (w < 0) return;
    S st; memset(&st, 0, sizeof st);
    for (int h = 0; h < 2; h++) {
        for (int i = 0; i < WL[w][h]; i++) { for (int k = 0; k < x->g[h][i]; k++) st.c[h][st.n[h]++] = '-'; st.c[h][st.n[h]++] = W[w][h][i]; }
        for (int k = 0; k < pen(W[w][h][WL[w][h] - 1]); k++) st.c[h][st.n[h]++] = '-';
    }
    st.p = 0;
    #pragma omp atomic
    full++;
    S br = *s; long lam = 1, pw = 1;
    for (; t < 100000; t++) {
        int uh; int r = trick(s, &uh);
        if (r == 1 || r == 2) return;
        if (eqpos(s, &st)) {
            #pragma omp atomic
            hits++;
            #pragma omp critical
            {
                printf("H %s ", WS[w]);
                for (int i = 0; i < st.n[0]; i++) putchar(st.c[0][i] & 0x7f); putchar('/');
                for (int i = 0; i < st.n[1]; i++) putchar(st.c[1][i] & 0x7f); putchar('\n');
            }
            return;
        }
        if (eqpos(s, &br)) return;
        if (lam == pw) { br = *s; pw *= 2; lam = 0; }
        lam++;
    }
}
static void dfs(T *x, long t) {
    long nn;
    #pragma omp atomic capture
    nn = ++nodes;
    if ((nn & ((1L << 27) - 1)) == 0) { fprintf(stderr, "progress: %.0f s, nodes %.3e, first branches done %d/%d, hits %ld, full games %ld\n", omp_get_wtime() - T0, (double)nn, TOPDONE, TOPN, hits, full); fflush(stderr); }
    S *s = &x->s; S br = *s; long lam = 1, pw = 1;
    for (; t < 100000; t++) {
        if (s->ended[0] && s->ended[1]) { if (s->rem == 0) finish(x, t); return; }
        S save = *s; int uh; int r = trick(s, &uh);
        if (r == 1 || r == 2) {
            #pragma omp atomic
            dead++;
            return;
        }
        if (r == 3) {
            int pos = 0; while (save.c[uh][pos] != UMARK) pos++;
            int k = save.rd[uh];
            /* (a) the hand ends here */
            if (k > 0) {
                uint64_t m[WB]; int any = 0;
                for (int b = 0; b < WB; b++) m[b] = 0;
                for (int i = 0; i < NW; i++) if ((save.m[i >> 6] >> (i & 63) & 1) && WL[i][uh] == k) { m[i >> 6] |= 1ULL << (i & 63); any = 1; }
                int tp = pen(save.last[uh]);
                if (any && tp <= save.rem) {
                    T y = *x; y.s = save; memcpy(y.s.m, m, sizeof m);
                    unsigned char ins[8]; for (int q = 0; q < tp; q++) ins[q] = '-';
                    replace_u(&y.s, uh, pos, ins, tp); y.s.ended[uh] = 1; y.s.rem -= tp; dfs(&y, t);
                }
            }
            /* (b) next court c with gap g */
            for (int ci = 0; ci < 5; ci++) {
                unsigned char c = (unsigned char[]){'J', 'Q', 'K', 'A', 'A' | FREE}[ci];
                uint64_t m[WB]; int any = 0;
                for (int b = 0; b < WB; b++) m[b] = 0;
                for (int i = 0; i < NW; i++) if ((save.m[i >> 6] >> (i & 63) & 1) && WL[i][uh] > k && W[i][uh][k] == c) { m[i >> 6] |= 1ULL << (i & 63); any = 1; }
                if (!any) continue;
                for (int g = 0; g <= save.rem; g++) {
                    /* keep only the words this gap can still complete: blanks left after g must cover the remaining
                       gaps (>= 0) and exactly the trailing penalties; the last court of a word forces its gap */
                    uint64_t mg[WB]; int anyg = 0; for (int b = 0; b < WB; b++) mg[b] = 0;
                    for (int i = 0; i < NW; i++) {
                        if (!(m[i >> 6] >> (i & 63) & 1)) continue;
                        int o = uh ^ 1, left = WL[i][uh] - (k + 1), lefto = save.ended[o] ? 0 : WL[i][o] - save.rd[o];
                        int need = pen(W[i][uh][WL[i][uh] - 1]) + (save.ended[o] ? 0 : pen(W[i][o][WL[i][o] - 1]));
                        int r2 = save.rem - g - need;
                        if (r2 < 0) continue;
                        if (left == 0 && lefto == 0 && r2 != 0) continue;
                        mg[i >> 6] |= 1ULL << (i & 63); anyg = 1;
                    }
                    if (!anyg) continue;
                    T y = *x; y.s = save; memcpy(y.s.m, mg, sizeof mg);
                    unsigned char ins[MAXL]; int q = 0; for (; q < g; q++) ins[q] = '-'; ins[q++] = c; ins[q++] = UMARK;
                    replace_u(&y.s, uh, pos, ins, q); y.s.rd[uh] = k + 1; y.s.last[uh] = c; y.s.rem -= g; y.g[uh][k] = g;
                    dfs(&y, t);
                }
            }
            return;
        }
        if (eqpos(s, &br)) {
            #pragma omp atomic
            uloops++;
            return;
        }
        if (lam == pw) { br = *s; pw *= 2; lam = 0; }
        lam++;
    }
}
int main(int argc, char **argv) {
    N = atoi(argv[1]); FILE *f = fopen(argv[2], "r"); char line[128];
    while (fgets(line, sizeof line, f) && NW < MAXW) {
        line[strcspn(line, "\r\n \t")] = 0; char *sl = strchr(line, '/'); if (!sl) continue;
        strcpy(WS[NW], line); WL[NW][0] = sl - line; WL[NW][1] = strlen(sl + 1);
        for (int i = 0; i < WL[NW][0]; i++) W[NW][0][i] = line[i] == '*' ? ('A' | FREE) : line[i];
        for (int i = 0; i < WL[NW][1]; i++) W[NW][1][i] = sl[1 + i] == '*' ? ('A' | FREE) : sl[1 + i];
        NW++;
    }
    T x0; memset(&x0, 0, sizeof x0); S *s = &x0.s;
    s->c[0][0] = UMARK; s->n[0] = 1; s->c[1][0] = UMARK; s->n[1] = 1; s->rem = N - 16;
    for (int i = 0; i < NW; i++) s->m[i >> 6] |= 1ULL << (i & 63);
    setvbuf(stdout, NULL, _IONBF, 0); double t0 = omp_get_wtime(); T0 = t0; TOPN = 5 * (N - 15);
    /* parallel over (first court of hand A, its gap) */
    #pragma omp parallel for schedule(dynamic, 1) collapse(2)
    for (int ci = 0; ci < 5; ci++) for (int g = 0; g <= N - 16; g++) {
        unsigned char c = (unsigned char[]){'J', 'Q', 'K', 'A', 'A' | FREE}[ci];
        T y = x0; uint64_t m[WB] = {0}; int any = 0;
        for (int i = 0; i < NW; i++) if (W[i][0][0] == c) { m[i >> 6] |= 1ULL << (i & 63); any = 1; }
        if (!any) {
            #pragma omp atomic
            TOPDONE++;
            continue; }
        memcpy(y.s.m, m, sizeof m);
        unsigned char ins[MAXL]; int q = 0; for (; q < g; q++) ins[q] = '-'; ins[q++] = c; ins[q++] = UMARK;
        replace_u(&y.s, 0, 0, ins, q); y.s.rd[0] = 1; y.s.last[0] = c; y.s.rem -= g; y.g[0][0] = g;
        dfs(&y, 0);
        int d;
        #pragma omp atomic capture
        d = ++TOPDONE;
        fprintf(stderr, "first branch court %d gap %d done (%d/%d), %.0f s, nodes %.3e, hits %ld\n", ci, g, d, TOPN, omp_get_wtime() - T0, (double)nodes, hits); fflush(stderr);
    }
    fprintf(stderr, "lazym N=%d words %d: hits %ld; nodes %ld, full games %ld, early deaths %ld, loops with unread parts %ld; time %.1f s\n",
            N, NW, hits, nodes, full, dead, uloops, omp_get_wtime() - t0);
    return 0;
}

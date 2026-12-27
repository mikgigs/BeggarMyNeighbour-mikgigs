/* lazy_p (2026-12-26): lazy.c + live progress (every 2^27 nodes and per first gap), unbuffered H lines. */
/* Lazy-spacing search of one all-A cell (exact; same hits as t3 with STOP=1).
   The gaps (blanks before each court) are fixed only when play reaches them: each hand holds a marker U where its
   unread courts start; a trick that reaches U is replayed once per possible gap value (depth first). A branch dies as
   soon as the game ends or a free card wins a trick (T3 stop); one early death removes every completion of the unread
   gaps. Once every gap is fixed, the start position is known and the game goes on with the usual on-cycle test
   (return to the start; Brent stops other cycles; cap 100000 tricks).
   If a game loops while some gaps are still unread (U never reached), that subtree is finished by plain enumeration.
   Usage: lazy N PATTERN   (stdout: "H own A/B" lines; stderr: counts and time). Build: gcc -O3 -fopenmp -o lazy lazy.c */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <omp.h>
#define FREE 0x80
#define UMARK 'U'
#define MAXL 160
typedef struct { unsigned char c[2][MAXL]; int n[2]; int p; int nxt[2]; int rem; int gaps[32]; } S;
static int N, la, lb, nc, ta, tb; static unsigned char crt[32];
static double T0; static int TOPDONE = 0, TOPN = 0; static long hits = 0, nodes = 0, leaves_full = 0, dead_early = 0, capped = 0, fallback = 0;
static inline int pen(unsigned char c) { c &= 0x7f; return c == 'J' ? 1 : c == 'Q' ? 2 : c == 'K' ? 3 : c == 'A' ? 4 : 0; }
static inline int hasU(S *s, int h) { return s->nxt[h] < (h ? lb : la); }
static inline int unread(S *s) { return (la - s->nxt[0]) + (lb - s->nxt[1]); }
/* expand the U of hand h (it is at position pos) with gap g */
static void expand(S *s, int h, int pos, int g) {
    unsigned char tmp[MAXL]; int k = 0, idx = s->nxt[h], ci = h ? la + idx : idx;
    for (int i = 0; i < g; i++) tmp[k++] = '-';
    tmp[k++] = crt[ci];
    int last = (idx == (h ? lb : la) - 1);
    if (last) { int t = h ? tb : ta; for (int i = 0; i < t; i++) tmp[k++] = '-'; } else tmp[k++] = UMARK;
    int tail = s->n[h] - pos - 1;
    memmove(s->c[h] + pos + k, s->c[h] + pos + 1, tail);
    memcpy(s->c[h] + pos, tmp, k); s->n[h] += k - 1;
    s->gaps[ci] = g; s->nxt[h]++; s->rem -= g;
}
/* one trick on a copy; returns: 0 ok, 1 game ended, 2 free win, 3 needs U of hand *uh, -1 */
static int trick(S *s, int *uh) {
    unsigned char pile[MAXL]; int np = 0, battle = 0, tp = 1, p = s->p; unsigned char last = 0;
    int pos[2] = {0, 0};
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
static void build_start(S *s, S *st) {   /* the full start position from the gaps */
    memset(st, 0, sizeof *st);
    for (int i = 0; i < nc; i++) {
        int h = i < la ? 0 : 1;
        for (int k = 0; k < s->gaps[i]; k++) st->c[h][st->n[h]++] = '-';
        st->c[h][st->n[h]++] = crt[i];
        if (i == la - 1) for (int k = 0; k < ta; k++) st->c[0][st->n[0]++] = '-';
    }
    for (int k = 0; k < tb; k++) st->c[1][st->n[1]++] = '-';
    st->p = 0;
}
static void report_hit(S *st) {
    #pragma omp critical
    {
        printf("H own ");
        for (int i = 0; i < st->n[0]; i++) putchar(st->c[0][i] & 0x7f); putchar('/');
        for (int i = 0; i < st->n[1]; i++) putchar(st->c[1][i] & 0x7f); putchar('\n');
    }
}
/* finish a fully revealed game from state s at trick t */
static void finish(S *s, long t) {
    S st; build_start(s, &st); S br = *s; long lam = 1, pw = 1;
    #pragma omp atomic
    leaves_full++;
    for (; t < 100000; t++) {
        int uh; int r = trick(s, &uh);
        if (r == 1 || r == 2) return;
        if (eqpos(s, &st)) {
            #pragma omp atomic
            hits++;
            report_hit(&st); return;
        }
        if (eqpos(s, &br)) return;
        if (lam == pw) { br = *s; pw *= 2; lam = 0; }
        lam++;
    }
    #pragma omp atomic
    capped++;
}
static void dfs(S *s, long t);
/* plain enumeration of all remaining gaps of state s0 (taken at trick t0 = 0 start; used rarely) */
static void enum_rest(S *s0) {
    int idx[32], m = 0;
    for (int i = 0; i < nc; i++) { int h = i < la ? 0 : 1; int j = h ? i - la : i; if (j >= s0->nxt[h]) idx[m++] = i; }
    int g[32] = {0}; g[m - 1] = s0->rem;
    while (1) {
        S s; memset(&s, 0, sizeof s); memcpy(s.gaps, s0->gaps, sizeof s.gaps);
        for (int k = 0; k < m; k++) s.gaps[idx[k]] = g[k];
        build_start(&s, &s); memcpy(s.gaps, s0->gaps, sizeof s.gaps); for (int k = 0; k < m; k++) s.gaps[idx[k]] = g[k];
        s.nxt[0] = la; s.nxt[1] = lb; s.rem = 0;
        /* replay from the start with the T3 stop */
        S c = s; long t = 0; int dead = 0;
        for (; t < 100000; t++) {
            int uh; int r = trick(&c, &uh);
            if (r == 1 || r == 2) { dead = 1; break; }
            S st; build_start(&s, &st);
            if (eqpos(&c, &st)) {
                #pragma omp atomic
                hits++;
                report_hit(&st); dead = 1; break;
            }
            if (t > 20000) break;
        }
        (void)dead;
        int i = m - 1; while (i > 0 && g[i] == 0) i--;
        if (i == 0) break;
        int v = g[i]; g[i] = 0; g[i - 1]++; g[m - 1] = v - 1;
    }
}
static void dfs(S *s, long t) {
    long nn;
    #pragma omp atomic capture
    nn = ++nodes;
    if ((nn & ((1L << 27) - 1)) == 0) { fprintf(stderr, "progress: %.0f s, nodes %.3e, first gaps done %d/%d, hits %ld, full games %ld\n", omp_get_wtime() - T0, (double)nn, TOPDONE, TOPN, hits, leaves_full); fflush(stderr); }
    S br = *s; long lam = 1, pw = 1; S start_partial = *s;
    for (; t < 100000; t++) {
        if (!unread(s)) { finish(s, t); return; }
        S save = *s; int uh; int r = trick(s, &uh);
        if (r == 1 || r == 2) {
            #pragma omp atomic
            dead_early++;
            return;
        }
        if (r == 3) {
            /* branch on the gap before the next unread court of hand uh, then replay this trick */
            int pos = 0; while (save.c[uh][pos] != UMARK) pos++;
            int lo = 0, hi = save.rem; if (unread(&save) == 1) lo = hi;
            for (int g = lo; g <= hi; g++) {
                S c = save; expand(&c, uh, pos, g); dfs(&c, t);
            }
            return;
        }
        if (eqpos(s, &br)) {   /* loops with unread gaps: finish this subtree by plain enumeration */
            #pragma omp atomic
            fallback++;
            enum_rest(&start_partial); return;
        }
        if (lam == pw) { br = *s; pw *= 2; lam = 0; }
        lam++;
    }
}
int main(int argc, char **argv) {
    N = atoi(argv[1]); const char *pat = argv[2]; const char *sl = strchr(pat, '/');
    la = sl - pat; lb = strlen(sl + 1); nc = la + lb;
    for (int i = 0; i < la; i++) crt[i] = pat[i] == '*' ? ('A' | FREE) : pat[i];
    for (int i = 0; i < lb; i++) crt[la + i] = sl[1 + i] == '*' ? ('A' | FREE) : sl[1 + i];
    ta = pen(crt[la - 1]); tb = pen(crt[nc - 1]); int bl = N - nc - ta - tb;
    if (bl < 0) { fprintf(stderr, "no placements\n"); return 0; }
    S s0; memset(&s0, 0, sizeof s0); s0.c[0][0] = UMARK; s0.n[0] = 1; s0.c[1][0] = UMARK; s0.n[1] = 1; s0.rem = bl;
    setvbuf(stdout, NULL, _IONBF, 0); double t0 = omp_get_wtime(); T0 = t0; TOPN = bl + 1;
    /* parallel over the first gap of hand A (the leader reads it first) */
    #pragma omp parallel for schedule(dynamic, 1)
    for (int g = 0; g <= bl; g++) { S c = s0; expand(&c, 0, 0, g); dfs(&c, 0);
        int d;
        #pragma omp atomic capture
        d = ++TOPDONE;
        fprintf(stderr, "first gap %d done (%d/%d), %.0f s, nodes %.3e, hits %ld\n", g, d, TOPN, omp_get_wtime() - T0, (double)nodes, hits); fflush(stderr); }
    fprintf(stderr, "lazy N=%d %s: hits %ld; search nodes %ld, games completed with all gaps %ld, early deaths %ld, "
            "fallback subtrees %ld, capped %ld; time %.1f s\n", N, pat, hits, nodes, leaves_full, dead_early, fallback, capped, omp_get_wtime() - t0);
    return 0;
}

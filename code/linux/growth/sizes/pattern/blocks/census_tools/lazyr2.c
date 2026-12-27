/* lazyr: lazy gaps AND lazy ranks.
   Word symbols per court: J Q K A = fixed rank; '?' = unknown rank in {Q,K,A}; '*' = unknown rank that must never win a
   trick (free court; this is the all-A method with the exact rank-demand stop).
   Gaps (blanks before each court) are fixed when play first reaches them (as lazy.c). A court of unknown rank keeps a
   lower bound lb (start 2); the rules ask about its rank only when the opponent has paid exactly lb blanks to it
   ("is the penalty complete?"): the search branches there: yes -> rank fixed (pen = lb), no -> lb+1. Pack: 4 Q, 4 K,
   4 A among the non-Jack courts; a branch dies when the fixed ranks and lower bounds can no longer be filled (Hall).
   A start position is a hit when it recurs (courts of unknown rank compared by identity, fixed ones by rank).
   The last court of each hand fixes the tail (its penalty in blanks): if it is unknown, main runs Q, K, A separately.
   Output: "H position" with unknown courts written as their lower bound digit (2 = any of Q K A, 3 = K or A,
   4 = A) and free courts as lower case. stderr: counts. Usage: lazyr N WORD  Build: gcc -O3 -fopenmp */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <omp.h>
#define MAXL 128
#define UM 'U'
#define BL '-'
typedef struct {
    unsigned char c[2][MAXL]; int n[2]; int p; int nxt[2]; int rem;
    unsigned char gaps[32], pen[32], lb[32];          /* pen 0 = unknown */
} S;
static int N, la, lb_, nc, ta, tb; static unsigned char wpen[32], wfree[32];
static long hits = 0, nodes = 0, dead = 0, unres = 0, capped = 0, branches_rank = 0;
static const char RL[5] = {'?', 'J', 'Q', 'K', 'A'};
static int NOHALL = 0, GAPFREE = 0; static long gap_cut = 0;
static int feasible(const S *s) { if (NOHALL) return 1;          /* Hall check for the 12 non-Jack courts: 4 Q, 4 K, 4 A */
    int f[5] = {0}, u3 = 0, u4 = 0;
    for (int i = 0; i < nc; i++) { if (wpen[i] == 1) continue;
        if (s->pen[i]) f[s->pen[i]]++; else if (s->lb[i] >= 4) u4++; else if (s->lb[i] == 3) u3++; }
    int rQ = 4 - f[2], rK = 4 - f[3], rA = 4 - f[4];
    if (rQ < 0 || rK < 0 || rA < 0) return 0;
    if (u4 > rA) return 0; if (u3 + u4 > rK + rA) return 0;
    return 1;
}
static void expand(S *s, int h, int pos, int g) {
    unsigned char tmp[MAXL]; int k = 0, idx = s->nxt[h], ci = h ? la + idx : idx;
    for (int i = 0; i < g; i++) tmp[k++] = BL;
    tmp[k++] = (unsigned char)(ci + 1);
    if (idx == (h ? lb_ : la) - 1) { int t = h ? tb : ta; for (int i = 0; i < t; i++) tmp[k++] = BL; } else tmp[k++] = UM;
    memmove(s->c[h] + pos + k, s->c[h] + pos + 1, s->n[h] - pos - 1); memcpy(s->c[h] + pos, tmp, k); s->n[h] += k - 1;
    s->gaps[ci] = g; s->nxt[h]++; s->rem -= g;
}
static inline int unread(const S *s) { return (la - s->nxt[0]) + (lb_ - s->nxt[1]); }
/* one trick: 0 ok, 1 game ended, 2 a free court would win (dead), 3 needs gap of hand *x, 4 needs rank of court *x */
static int trick(S *s, int *x) {
    unsigned char pile[MAXL]; int np = 0, battle = 0, paid = 0, cur = -1, p = s->p, pos[2] = {0, 0};
    for (;;) {
        if (pos[p] >= s->n[p]) return 1;
        unsigned char c = s->c[p][pos[p]];
        if (c == UM) { *x = p; return 3; }
        pos[p]++; pile[np++] = c;
        if (c == BL) {
            if (!battle) { p ^= 1; continue; }
            paid++;
            int pe = s->pen[cur];
            if (pe) { if (paid == pe) break; continue; }
            if (paid == s->lb[cur]) { *x = cur; return 4; }
            continue;
        }
        battle = 1; cur = c - 1; paid = 0; p ^= 1;
    }
    if (wfree[cur]) return 2;                  /* a fixed rank on a free court cannot win (only reachable via pen) */
    p ^= 1;
    for (int h = 0; h < 2; h++) { memmove(s->c[h], s->c[h] + pos[h], s->n[h] - pos[h]); s->n[h] -= pos[h]; }
    memcpy(s->c[p] + s->n[p], pile, np); s->n[p] += np; s->p = p;
    return 0;
}
static inline unsigned key(const S *s, unsigned char c) { return (c == BL || c == UM) ? c : (s->pen[c - 1] ? 200 + s->pen[c - 1] : c); }
static int eqpos(const S *a, const S *b, const S *r) {   /* r gives the rank knowledge used for both */
    if (a->p != b->p || a->n[0] != b->n[0] || a->n[1] != b->n[1]) return 0;
    for (int h = 0; h < 2; h++) for (int i = 0; i < a->n[h]; i++) if (key(r, a->c[h][i]) != key(r, b->c[h][i])) return 0;
    return 1;
}
static void build_start(const S *s, S *st) {
    memset(st, 0, sizeof *st);
    for (int i = 0; i < nc; i++) { int h = i < la ? 0 : 1;
        for (int k = 0; k < s->gaps[i]; k++) st->c[h][st->n[h]++] = BL;
        st->c[h][st->n[h]++] = (unsigned char)(i + 1);
        if (i == la - 1) for (int k = 0; k < ta; k++) st->c[0][st->n[0]++] = BL; }
    for (int k = 0; k < tb; k++) st->c[1][st->n[1]++] = BL;
    st->p = 0;
}
static void report(const S *s, const S *st) {
    char out[2 * MAXL]; int k = 0;
    for (int h = 0; h < 2; h++) { for (int i = 0; i < st->n[h]; i++) { unsigned char c = st->c[h][i];
            if (c == BL) out[k++] = '-';
            else { int ci = c - 1; char ch = s->pen[ci] ? RL[s->pen[ci]] : (char)('0' + s->lb[ci]); if (wfree[ci] && ch >= 'A') ch += 32; else if (wfree[ci]) ch = (char)('a' + s->lb[ci] - 2) ; out[k++] = ch; } }
        if (!h) out[k++] = '/'; }
    out[k] = 0;
    #pragma omp critical
    printf("H %s\n", out);
}
static void dfs(S *s, long t, const S *start);
static void branch_rank(const S *save, int b, long t, const S *start) {
    #pragma omp atomic
    branches_rank++;
    if (!wfree[b]) { S y = *save; y.pen[b] = y.lb[b]; if (feasible(&y)) dfs(&y, t, start); }
    if (save->lb[b] < 4) { S y = *save; y.lb[b]++; if (feasible(&y)) dfs(&y, t, start); }
    else if (wfree[b]) {
        #pragma omp atomic
        dead++;
    }
}
static unsigned long long *HT; static unsigned long HM; static long tb_all = 0, distinct = 0, distinct_read = 0, nodes_read = 0;
static void measure(const S *s) {
    unsigned long long h = 1469598103934665603ULL;
    #define MIX(x) { h ^= (unsigned long long)(x); h *= 1099511628211ULL; }
    MIX(s->p); MIX(s->n[0]); MIX(s->n[1]); MIX(s->nxt[0]); MIX(s->nxt[1]); MIX(s->rem);
    for (int k = 0; k < 2; k++) for (int i = 0; i < s->n[k]; i++) MIX(s->c[k][i]);
    for (int i = 0; i < nc; i++) { MIX(s->pen[i]); MIX(s->lb[i]); }
    tb_all++; if (!h) h = 1; int rd = !unread(s); if (rd) nodes_read++;
    for (unsigned long i = h & HM;; i = (i + 1) & HM) { if (HT[i] == h) return; if (!HT[i]) { HT[i] = h; distinct++; if (rd) distinct_read++; return; } }
}
static void dfs(S *s, long t, const S *start) {
    #pragma omp atomic
    nodes++;

    S st; const S *stp = start;
    if (!stp && !unread(s)) { build_start(s, &st); stp = &st; }
    S br = *s; long lam = 1, pw = 1;
    for (; t < 100000; t++) {
        if (!stp && !unread(s)) { build_start(s, &st); stp = &st; br = *s; lam = 1; pw = 1; }
        S save = *s; int x; int r = trick(s, &x);
        if (r == 1 || r == 2) {
            #pragma omp atomic
            dead++;
            return;
        }
        if (r == 3) {
            int pos = 0; while (save.c[x][pos] != UM) pos++;
            int lo = 0, hi = save.rem; if (unread(&save) == 1) lo = hi;
            int idx = save.nxt[x], ci = x ? la + idx : idx, pf = GAPFREE && idx > 0 && wfree[ci - 1];
            for (int g = lo; g <= hi; g++) { S y = save;
                if (pf) { if (g > 3) {
                        #pragma omp atomic
                        gap_cut++;
                        continue; }
                    if (y.lb[ci - 1] < g + 1) { y.lb[ci - 1] = g + 1; if (!feasible(&y)) {
                        #pragma omp atomic
                        gap_cut++;
                        continue; } } }
                expand(&y, x, pos, g); dfs(&y, t, stp == &st ? NULL : stp); }
            return;
        }
        if (r == 4) { branch_rank(&save, x, t, stp == &st ? NULL : stp); return; }
        if (HT) measure(s);
        if (stp && eqpos(s, stp, s)) {
            #pragma omp atomic
            hits++;
            report(s, stp); return;
        }
        if (eqpos(s, &br, s)) {
            if (!stp) {
                #pragma omp atomic
                unres++;
            }
            return;
        }
        if (lam == pw) { br = *s; pw *= 2; lam = 0; }
        lam++;
    }
    #pragma omp atomic
    capped++;
}
int main(int argc, char **argv) {
    NOHALL = getenv("NOHALL") != NULL; GAPFREE = getenv("GAPFREE") != NULL; if (getenv("MEASURE")) { HM = (1UL << 28) - 1; HT = calloc(HM + 1, 8); } N = atoi(argv[1]); const char *w = argv[2]; const char *sl = strchr(w, '/');
    la = sl - w; lb_ = strlen(sl + 1); nc = la + lb_;
    char word[40]; int k = 0; for (int i = 0; i < la; i++) word[k++] = w[i]; for (int i = 0; i < lb_; i++) word[k++] = sl[1 + i];
    double t0 = omp_get_wtime();
    /* last courts of unknown rank: run each rank separately */
    const char *opt[2]; char lastq[2][4] = {"Q", "QKA"};
    for (int h = 0; h < 2; h++) { char c = word[h ? nc - 1 : la - 1]; opt[h] = (c == '?' || c == '*') ? "QKA" : (c == 'J' ? "J" : c == 'Q' ? "Q" : c == 'K' ? "K" : "A"); }
    (void)lastq;
    for (const char *o0 = opt[0]; *o0; o0++) for (const char *o1 = opt[1]; *o1; o1++) {
        S s0; memset(&s0, 0, sizeof s0);
        for (int i = 0; i < nc; i++) {
            char c = word[i]; wfree[i] = (c == '*'); s0.lb[i] = 2;
            s0.pen[i] = c == 'J' ? 1 : c == 'Q' ? 2 : c == 'K' ? 3 : c == 'A' ? 4 : 0;
            wpen[i] = s0.pen[i];
        }
        int i0 = la - 1, i1 = nc - 1; char c0 = *o0, c1 = *o1;
        s0.pen[i0] = c0 == 'J' ? 1 : c0 == 'Q' ? 2 : c0 == 'K' ? 3 : 4; s0.pen[i1] = c1 == 'J' ? 1 : c1 == 'Q' ? 2 : c1 == 'K' ? 3 : 4;
        if (wfree[i0] || wfree[i1]) { fprintf(stderr, "last court of a hand cannot be free\n"); return 1; }
        if (!feasible(&s0)) continue;
        ta = s0.pen[i0]; tb = s0.pen[i1]; int bl = N - nc - ta - tb; if (bl < 0) continue;
        s0.c[0][0] = UM; s0.n[0] = 1; s0.c[1][0] = UM; s0.n[1] = 1; s0.rem = bl;
        #pragma omp parallel for schedule(dynamic, 1)
        for (int g = 0; g <= bl; g++) { S c = s0; expand(&c, 0, 0, g); dfs(&c, 0, NULL); }
    }
    if (HT) fprintf(stderr, "MEASURE: trick boundaries %ld, distinct states %ld (%.2fx); fully read nodes %ld, distinct %ld (%.2fx)\n", tb_all, distinct, (double)tb_all / distinct, nodes_read, distinct_read, (double)nodes_read / (distinct_read ? distinct_read : 1));
    fprintf(stderr, "lazyr N=%d %s: hits %ld; nodes %ld, rank branches %ld, deaths %ld, loops with unread gaps %ld, capped %ld, gap cuts %ld; %.1f s\n",
            N, w, hits, nodes, branches_rank, dead, unres, capped, gap_cut, omp_get_wtime() - t0);
    return 0;
}

/* lazycensus5 = lazycensus4 (lazy cards, mid-trick cut, leader cut) + LAZY RANKS.
   A revealed card is blank, J or H (a Q/K/A whose rank is not yet fixed, with a lower bound lb on its penalty, start 2).
   Its rank is fixed only when the rules ask "is its penalty paid in full?" (paid == lb: yes -> rank of penalty lb;
   no -> lb+1) or a string comparison needs it. A leaf counts every completion: every rank assignment to the open H
   courts that respects the bounds and the remaining 4 Q / 4 K / 4 A, times the orders of the unrevealed cards.
   Build: gcc -O3 -march=native -fopenmp -o lazycensus5 lazycensus5.c     Usage: lazycensus5 N */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <omp.h>
typedef unsigned long long u64;
#define CAP 200000
static int pen(char c) { return c == 'J' ? 1 : c == 'Q' ? 2 : c == 'K' ? 3 : c == 'A' ? 4 : 0; }
static const char RBYPEN[5] = {0, 'J', 'Q', 'K', 'A'};
typedef struct { unsigned char c[64]; int h, n; } Hand;
/* counts: nB, nJ unrevealed blanks / Jacks; rQ rK rA = Q/K/A not yet FIXED (unrevealed or open H); u[2..4] open H by lb */
typedef struct { Hand H[2]; int p; long t; unsigned char val[64], lb[64]; int nB, nJ, rQ, rK, rA, u[5]; } St;
typedef struct { u64 pos, cyc, sml, end, cap; } Cnt;
static u64 C[64][64];
static int MIDCUT = 1, LEADCUT = 1;
static inline unsigned char pop(Hand *x) { unsigned char v = x->c[x->h]; x->h = (x->h + 1) & 63; x->n--; return v; }
static inline void push(Hand *x, unsigned char v) { x->c[(x->h + x->n) & 63] = v; x->n++; }
static inline int res(const St *s, unsigned char tk) { return tk < 128 ? tk : s->val[tk - 128]; }   /* 0 unknown, 'H' open */
static inline int feasible(const St *s) {
    if (s->rQ < 0 || s->rK < 0 || s->rA < 0) return 0;
    if (s->u[4] > s->rA) return 0; if (s->u[3] + s->u[4] > s->rK + s->rA) return 0;
    if (s->u[2] + s->u[3] + s->u[4] > s->rQ + s->rK + s->rA) return 0; return 1;
}
static u64 mult5(int a, int b, int c, int d, int e) { int t = a; u64 w = 1; t += b; w *= C[t][b]; t += c; w *= C[t][c]; t += d; w *= C[t][d]; t += e; w *= C[t][e]; return w; }
static u64 weight(const St *s) {   /* completions of the open H ranks and the unrevealed cards */
    int u2 = s->u[2], u3 = s->u[3], u4 = s->u[4];
    if (!u2 && !u3 && !u4) return mult5(s->nB, s->nJ, s->rQ, s->rK, s->rA);
    u64 w = 0; int A0 = s->rA - u4; if (A0 < 0) return 0;
    for (int k3 = 0; k3 <= u3; k3++) { int K1 = s->rK - k3, A1 = A0 - (u3 - k3); if (K1 < 0 || A1 < 0) continue;
        for (int q2 = 0; q2 <= u2; q2++) for (int k2 = 0; k2 + q2 <= u2; k2++) { int a2 = u2 - q2 - k2;
            int Q = s->rQ - q2, K = K1 - k2, A = A1 - a2; if (Q < 0 || K < 0 || A < 0) continue;
            w += C[u3][k3] * C[u2][q2] * C[u2 - q2][k2] * mult5(s->nB, s->nJ, Q, K, A); } }
    return w;
}
typedef struct { int N, m0; unsigned char start[72]; Cnt cnt; char *cyc; size_t cycn, cyccap; } Job;
static void leaf(Job *j, const St *s, int kind) {
    u64 w = weight(s); j->cnt.pos += w;
    if (kind == 0) j->cnt.end += w; else if (kind == 1) j->cnt.sml += w; else if (kind == 3) j->cnt.cap += w;
    else {
        j->cnt.cyc += w; char line[80]; int k = 0; line[k++] = 'C'; line[k++] = ' ';
        for (int i = 0; i <= j->N; i++) { unsigned char tk = j->start[i]; int r = tk == '/' ? '/' : res(s, tk); line[k++] = r ? r : '?'; }
        line[k++] = '\n'; line[k] = 0;
        if (j->cycn + k + 1 > j->cyccap) { j->cyccap = j->cyccap * 2 + 4096; j->cyc = realloc(j->cyc, j->cyccap); }
        memcpy(j->cyc + j->cycn, line, k + 1); j->cycn += k;
    }
}
static void dfs(Job *j, St *s);
static void reveal(Job *j, const St *save, int k) {          /* unknown card k: blank, J or open H */
    if (save->nB) { St y = *save; y.val[k] = '-'; y.nB--; dfs(j, &y); }
    if (save->nJ) { St y = *save; y.val[k] = 'J'; y.nJ--; dfs(j, &y); }
    if (save->rQ + save->rK + save->rA > save->u[2] + save->u[3] + save->u[4]) {
        St y = *save; y.val[k] = 'H'; y.lb[k] = 2; y.u[2]++; if (feasible(&y)) dfs(j, &y); }
}
static void fixrank(Job *j, const St *save, int k) {         /* open H k: every rank allowed by its bound */
    for (int pe = save->lb[k]; pe <= 4; pe++) { St y = *save; y.u[save->lb[k]]--; char r = RBYPEN[pe]; y.val[k] = r;
        if (r == 'Q') y.rQ--; else if (r == 'K') y.rK--; else y.rA--; if (feasible(&y)) dfs(j, &y); }
}
static void question(Job *j, const St *save, int k) {        /* paid == lb: complete (rank = lb) or not (lb + 1) */
    int l = save->lb[k];
    { St y = *save; y.u[l]--; char r = RBYPEN[l]; y.val[k] = r; if (r == 'Q') y.rQ--; else if (r == 'K') y.rK--; else y.rA--; if (feasible(&y)) dfs(j, &y); }
    if (l < 4) { St y = *save; y.u[l]--; y.u[l + 1]++; y.lb[k] = l + 1; if (feasible(&y)) dfs(j, &y); }
}
static void dfs(Job *j, St *s) {
    unsigned char pile[64], cur[72];
    for (;;) {
        St save = *s; int np = 0, battle = 0, paid = 0, p = s->p, curk = -1, curpen = 0;
        int sz0 = s->H[0].n, sz1 = s->H[1].n, pl0 = 0, pl1 = 0, done = 0;
        while (!done) {
            Hand *h = &s->H[p]; if (!h->n) break;
            unsigned char tk = pop(h);
            if (p) pl1++; else pl0++;
            if (MIDCUT && sz0 - pl0 < j->m0 && sz1 - pl1 < j->m0) { leaf(j, s, 1); return; }
            int c = res(s, tk);
            if (!c) { reveal(j, &save, tk - 128); return; }
            pile[np++] = tk;
            if (c == '-') {
                if (!battle) { p ^= 1; continue; }
                paid++;
                if (curpen) { if (paid == curpen) done = 1; continue; }
                /* open H court: its bound */
                int cv = s->val[curk];
                if (cv != 'H') { curpen = pen((char)cv); if (paid == curpen) done = 1; continue; }
                if (paid == s->lb[curk]) { question(j, &save, curk); return; }
                continue;
            }
            battle = 1; paid = 0; p ^= 1;
            if (c == 'H') { curk = tk - 128; curpen = 0; } else { curk = -1; curpen = pen((char)c); }
        }
        if (!done) { leaf(j, s, 0); return; }                 /* a hand ran out during the trick */
        p ^= 1; for (int i = 0; i < np; i++) push(&s->H[p], pile[i]); s->p = p; s->t++;
        if (!s->H[0].n || !s->H[1].n) { leaf(j, s, 0); return; }
        int m = s->H[0].n < s->H[1].n ? s->H[0].n : s->H[1].n;
        if (m < j->m0) { leaf(j, s, 1); return; }
        if (m == j->m0) {
            int k = 0; const Hand *a = &s->H[p], *b = &s->H[p ^ 1];
            for (int i = 0; i < a->n; i++) cur[k++] = a->c[(a->h + i) & 63];
            cur[k++] = '/';
            for (int i = 0; i < b->n; i++) cur[k++] = b->c[(b->h + i) & 63];
            int r = 0;
            for (int i = 0; i <= j->N; i++) {
                unsigned char x = cur[i], y = j->start[i];
                if (x == y) continue;
                int vx = x == '/' ? '/' : res(s, x), vy = y == '/' ? '/' : res(s, y);
                if (!vx) { reveal(j, &save, x - 128); return; }
                if (!vy) { reveal(j, &save, y - 128); return; }
                if (vx == 'H' || vy == 'H') {
                    int other = vx == 'H' ? vy : vx;
                    if (vx == 'H' && vy == 'H') { fixrank(j, &save, x - 128); return; }
                    if (other == '-' || other == '/') { r = vx == 'H' ? 1 : -1; break; }   /* any Q/K/A > '-', '/' */
                    fixrank(j, &save, (vx == 'H' ? x : y) - 128); return;
                }
                if (vx != vy) { r = vx < vy ? -1 : 1; break; }
            }
            if (r == 0) {
                for (int i = 0; i <= j->N; i++) { unsigned char y = j->start[i]; if (y < 128) continue;
                    int v = s->val[y - 128]; if (!v) { reveal(j, &save, y - 128); return; } if (v == 'H') { fixrank(j, &save, y - 128); return; } }
                leaf(j, s, 2); return;
            }
            if (r < 0) { leaf(j, s, 1); return; }
        }
        if (s->t > CAP) { leaf(j, s, 3); return; }
    }
}
int main(int argc, char **argv) {
    int n = atoi(argv[1]); MIDCUT = getenv("NOMIDCUT") == NULL; LEADCUT = getenv("NOLEADCUT") == NULL;
    for (int i = 0; i < 64; i++) { C[i][0] = 1; for (int k = 1; k <= i; k++) C[i][k] = C[i - 1][k - 1] + (k < i ? C[i - 1][k] : 0); }
    const char courts[4] = {'J', 'Q', 'K', 'A'}; const char F3[3] = {'-', 'J', 'H'};
    static int jobs[64 * 64 * 10][5]; static double jw[64 * 64 * 10]; int nj = 0; double W = 0;
    for (int x = 0; x < 4; x++) for (int y = 0; y < 4; y++) {
        int bl = n - 16 - pen(courts[x]) - pen(courts[y]); if (bl < 0) continue;
        int ls = n - 2 - pen(courts[x]) - pen(courts[y]);
        for (int a = 0; a <= ls; a++) for (int f0 = (a > 0 ? 0 : -1); f0 < (a > 0 ? 3 : 0); f0++) for (int f1 = (a < ls ? 0 : -1); f1 < (a < ls ? 3 : 0); f1++) {
            jobs[nj][0] = x; jobs[nj][1] = y; jobs[nj][2] = a; jobs[nj][3] = f0; jobs[nj][4] = f1; jw[nj] = 0; nj++; }
    }
    static Cnt tot[4][4]; static char *cycall[4][4]; static size_t cyclen[4][4];
    double t0 = omp_get_wtime(); int doneJ = 0; double Wd = 0; int skipped = 0;
    fprintf(stderr, "size %d: %d units\n", n, nj);
    #pragma omp parallel for schedule(dynamic, 1)
    for (int q = 0; q < nj; q++) {
        int x = jobs[q][0], y = jobs[q][1], a = jobs[q][2], f0 = jobs[q][3], f1 = jobs[q][4]; char c1 = courts[x], c2 = courts[y];
        St s; memset(&s, 0, sizeof s);
        s.nB = n - 16 - pen(c1) - pen(c2); s.nJ = 4 - (c1 == 'J') - (c2 == 'J');
        s.rQ = 4 - (c1 == 'Q') - (c2 == 'Q'); s.rK = 4 - (c1 == 'K') - (c2 == 'K'); s.rA = 4 - (c1 == 'A') - (c2 == 'A');
        int ls = s.nB + s.nJ + s.rQ + s.rK + s.rA;
        Job j; memset(&j, 0, sizeof j); j.N = n; int k = 0;
        for (int i = 0; i < a; i++) { push(&s.H[0], 128 + i); j.start[k++] = 128 + i; }
        push(&s.H[0], c1); j.start[k++] = c1; for (int i = 0; i < pen(c1); i++) { push(&s.H[0], '-'); j.start[k++] = '-'; }
        j.start[k++] = '/';
        for (int i = a; i < ls; i++) { push(&s.H[1], 128 + i); j.start[k++] = 128 + i; }
        push(&s.H[1], c2); j.start[k++] = c2; for (int i = 0; i < pen(c2); i++) { push(&s.H[1], '-'); j.start[k++] = '-'; }
        int ok = 1;
        for (int z = 0; z < 2; z++) { int f = z ? f1 : f0, idx = z ? a : 0; if (f < 0) continue;
            char v = F3[f]; s.val[idx] = v;
            if (v == '-') { if (!s.nB--) ok = 0; } else if (v == 'J') { if (!s.nJ--) ok = 0; }
            else { s.lb[idx] = 2; s.u[2]++; if (s.rQ + s.rK + s.rA < s.u[2]) ok = 0; } }
        if (s.nB < 0 || s.nJ < 0) ok = 0;
        j.m0 = s.H[0].n < s.H[1].n ? s.H[0].n : s.H[1].n;
        u64 w0 = ok ? weight(&s) : 0;
        if (ok) { if (LEADCUT && s.H[0].n <= s.H[1].n) leaf(&j, &s, 1); else dfs(&j, &s); }
        #pragma omp critical
        {
            Cnt *T = &tot[x][y]; T->pos += j.cnt.pos; T->cyc += j.cnt.cyc; T->sml += j.cnt.sml; T->end += j.cnt.end; T->cap += j.cnt.cap;
            if (j.cycn) { cycall[x][y] = realloc(cycall[x][y], cyclen[x][y] + j.cycn + 1); memcpy(cycall[x][y] + cyclen[x][y], j.cyc, j.cycn + 1); cyclen[x][y] += j.cycn; }
            doneJ++; Wd += (double)w0; if (!ok) skipped++;
            if (doneJ % 200 == 0 || doneJ == nj) { fprintf(stderr, "%d/%d units, positions %.4e, %.0f s\n", doneJ, nj, Wd, omp_get_wtime() - t0); fflush(stderr); }
        }
        free(j.cyc);
    }
    Cnt all = {0};
    for (int x = 0; x < 4; x++) for (int y = 0; y < 4; y++) {
        Cnt *T = &tot[x][y]; if (!T->pos) continue;
        printf("U %c%c %llu %llu %llu %llu %llu\n", courts[x], courts[y], T->pos, T->cyc, T->sml, T->end, T->cap);
        if (cyclen[x][y]) fputs(cycall[x][y], stdout);
        all.pos += T->pos; all.cyc += T->cyc; all.sml += T->sml; all.end += T->end; all.cap += T->cap;
    }
    printf("TOTAL n=%d positions %llu cycles %llu smaller %llu end %llu cap %llu; %.1f s\n", n, all.pos, all.cyc, all.sml, all.end, all.cap, omp_get_wtime() - t0);
    return 0;
}

/* lazycensus: the cycle census of cycle_census.cpp (2026-12-04) with LAZY cards.
   Same positions: tails t1 = c1 + pen(c1) blanks (leader), t2 = c2 + pen(c2) blanks (other); the middle multiset M in
   every order S; every split a: L = S[0:a] + t1, O = S[a:] + t2. Same decision: play forward; END if a hand empties;
   SMALLER if the smaller hand shrinks below m0, or has size m0 and "L/O" < start; CYCLE if the start returns; CAP.
   Lazy: the cards of S are unknown variables; a variable gets a rank only when play (or a string comparison) needs it,
   branching over the ranks still left. A branch that dies stands for all completions of its unknown cards and is
   counted with their number (multinomial). So the totals per category must equal the plain census exactly.
   Two exact cuts (proved 2026-12-05); they move positions between END and SMALLER only:
   MIDCUT (env NOMIDCUT=1 off): in a trick, once both players have played so many cards that each would drop below m0
     if it lost, the position dies mid-trick, whoever wins (the value of the card just played is not needed).
   LEADCUT (env NOLEADCUT=1 off): at the canonical position the leader's hand is strictly bigger than the other's.
   Work units: (tail courts, split, first card of each front). Checks against cycle_census.cpp: 20 and 22 identical
   in every category (no cuts) and in positions and cycles (with cuts); 24: 5,425,672,502,250 positions, the same 10
   cycles, 4,447 s on 12 threads vs 30,360 s (MIDCUT only; LEADCUT adds 1.6x at 20).
   Output: per (c1,c2): positions cycles smaller end cap; cycles as lines "C L/O" ('?' = never needed: all values).
   Build: gcc -O3 -march=native -fopenmp -o lazycensus lazycensus.c     Usage: lazycensus N   (OMP_NUM_THREADS) */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <omp.h>
typedef unsigned long long u64;
#define CAP 200000
static const char RK[5] = {'-', 'A', 'J', 'K', 'Q'};          /* ascending ASCII, as memcmp */
static int ri(char c) { return c == '-' ? 0 : c == 'A' ? 1 : c == 'J' ? 2 : c == 'K' ? 3 : 4; }
static int pen(char c) { return c == 'J' ? 1 : c == 'Q' ? 2 : c == 'K' ? 3 : c == 'A' ? 4 : 0; }
/* token: a rank char, or 128 + k for variable S[k] */
typedef struct { unsigned char c[64]; int h, n; } Hand;
typedef struct { Hand H[2]; int p; long t; unsigned char val[64]; int cnt[5]; } St;
typedef struct { u64 pos, cyc, sml, end, cap; } Cnt;
static u64 C[64][64]; static int MIDCUT = 1, LEADCUT = 1;
static u64 multi(const int *cnt) { int t = 0; u64 w = 1; for (int r = 0; r < 5; r++) { t += cnt[r]; w *= C[t][cnt[r]]; } return w; }
static inline unsigned char pop(Hand *x) { unsigned char v = x->c[x->h]; x->h = (x->h + 1) & 63; x->n--; return v; }
static inline void push(Hand *x, unsigned char v) { x->c[(x->h + x->n) & 63] = v; x->n++; }
static inline int res(const St *s, unsigned char tk) { return tk < 128 ? tk : s->val[tk - 128]; }  /* 0 = unknown */

typedef struct { int N, m0, ns; unsigned char start[72]; Cnt cnt; char *cyc; size_t cycn, cyccap; } Job;

static void leaf(Job *j, const St *s, int kind) {
    u64 w = multi(s->cnt); j->cnt.pos += w;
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
static void branch(Job *j, const St *save, int k) {
    for (int r = 0; r < 5; r++) if (save->cnt[r]) { St y = *save; y.val[k] = RK[r]; y.cnt[r]--; dfs(j, &y); }
}
static void dfs(Job *j, St *s) {
    unsigned char pile[64], cur[72];
    for (;;) {
        St save = *s; int np = 0, battle = 0, to_play = 1, p = s->p;
        int sz0 = s->H[0].n, sz1 = s->H[1].n, pl0 = 0, pl1 = 0;
        while (to_play > 0) {
            Hand *h = &s->H[p]; if (!h->n) break;
            unsigned char tk = pop(h);
            if (p) pl1++; else pl0++;
            if (MIDCUT && sz0 - pl0 < j->m0 && sz1 - pl1 < j->m0) { leaf(j, s, 1); return; }  /* the loser drops below m0 */
            int c = res(s, tk);
            if (!c) { branch(j, &save, tk - 128); return; }
            pile[np++] = (unsigned char)c;
            if (c == '-') { if (battle) to_play--; else p ^= 1; } else { battle = 1; to_play = pen((char)c); p ^= 1; }
        }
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
                if (x == y) continue;                                  /* same rank or same variable */
                int vx = x == '/' ? '/' : res(s, x), vy = y == '/' ? '/' : res(s, y);
                if (!vx) { branch(j, &save, x - 128); return; }
                if (!vy) { branch(j, &save, y - 128); return; }
                if (vx != vy) { r = vx < vy ? -1 : 1; break; }
            }
            if (r == 0) {
                /* cycle for every completion of the cards still unknown: fix them so each concrete cycle is listed */
                for (int i = 0; i <= j->N; i++) { unsigned char y = j->start[i]; if (y >= 128 && !s->val[y - 128]) { branch(j, &save, y - 128); return; } }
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
    const char courts[4] = {'J', 'Q', 'K', 'A'};
    static int jobs[64 * 64 * 30][5]; static double jw[64 * 64 * 30]; int nj = 0; double W = 0;
    for (int x = 0; x < 4; x++) for (int y = 0; y < 4; y++) {
        int bl = n - 16 - pen(courts[x]) - pen(courts[y]); if (bl < 0) continue;
        int ls = n - 2 - pen(courts[x]) - pen(courts[y]);
        for (int a = 0; a <= ls; a++) for (int f0 = (a > 0 ? 0 : -1); f0 < (a > 0 ? 5 : 0); f0++) for (int f1 = (a < ls ? 0 : -1); f1 < (a < ls ? 5 : 0); f1++) {
            int cnt[5] = {n - 16, 4, 4, 4, 4}; cnt[ri(courts[x])]--; cnt[ri(courts[y])]--; cnt[0] -= pen(courts[x]) + pen(courts[y]);
            if (f0 >= 0 && --cnt[f0] < 0) continue; if (f1 >= 0 && --cnt[f1] < 0) continue;
            jobs[nj][0] = x; jobs[nj][1] = y; jobs[nj][2] = a; jobs[nj][3] = f0; jobs[nj][4] = f1; jw[nj] = (double)multi(cnt); W += jw[nj]; nj++; }
    }
    static Cnt tot[4][4]; static char *cycall[4][4]; static size_t cyclen[4][4];
    double t0 = omp_get_wtime(); int doneJ = 0; double Wd = 0;
    fprintf(stderr, "size %d: %d units, %.6e positions\n", n, nj, W);
    /* biggest jobs (balanced splits) first */
    #pragma omp parallel for schedule(dynamic, 1)
    for (int q = 0; q < nj; q++) {
        int x = jobs[q][0], y = jobs[q][1], a = jobs[q][2], f0 = jobs[q][3], f1 = jobs[q][4]; char c1 = courts[x], c2 = courts[y];
        int cnt[5] = {n - 16, 4, 4, 4, 4}; cnt[ri(c1)]--; cnt[ri(c2)]--; cnt[0] -= pen(c1) + pen(c2);
        int ls = 0; for (int r = 0; r < 5; r++) ls += cnt[r];
        Job j; memset(&j, 0, sizeof j); j.N = n;
        St s; memset(&s, 0, sizeof s); memcpy(s.cnt, cnt, sizeof cnt);
        int k = 0;
        for (int i = 0; i < a; i++) { push(&s.H[0], 128 + i); j.start[k++] = 128 + i; }
        push(&s.H[0], c1); j.start[k++] = c1; for (int i = 0; i < pen(c1); i++) { push(&s.H[0], '-'); j.start[k++] = '-'; }
        j.start[k++] = '/';
        for (int i = a; i < ls; i++) { push(&s.H[1], 128 + i); j.start[k++] = 128 + i; }
        push(&s.H[1], c2); j.start[k++] = c2; for (int i = 0; i < pen(c2); i++) { push(&s.H[1], '-'); j.start[k++] = '-'; }
        if (f0 >= 0) { s.val[0] = RK[f0]; s.cnt[f0]--; } if (f1 >= 0) { s.val[a] = RK[f1]; s.cnt[f1]--; }
        j.m0 = s.H[0].n < s.H[1].n ? s.H[0].n : s.H[1].n;
        if (LEADCUT && s.H[0].n <= s.H[1].n) leaf(&j, &s, 1);   /* canonical: the leader is strictly the bigger hand */
        else dfs(&j, &s);
        #pragma omp critical
        {
            Cnt *T = &tot[x][y]; T->pos += j.cnt.pos; T->cyc += j.cnt.cyc; T->sml += j.cnt.sml; T->end += j.cnt.end; T->cap += j.cnt.cap;
            if (j.cycn) { cycall[x][y] = realloc(cycall[x][y], cyclen[x][y] + j.cycn + 1); memcpy(cycall[x][y] + cyclen[x][y], j.cyc, j.cycn + 1); cyclen[x][y] += j.cycn; }
            doneJ++; Wd += jw[q]; double el = omp_get_wtime() - t0;
            if (doneJ % 50 == 0 || doneJ == nj) { fprintf(stderr, "%d/%d units, positions %.2f%%, %.0f s, cycles so far %llu\n", doneJ, nj, 100 * Wd / W, el, (unsigned long long)0); fflush(stderr); }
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

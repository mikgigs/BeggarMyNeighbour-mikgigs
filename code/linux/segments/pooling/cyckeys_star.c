/* cyckeys: read deals (lines; the first field containing '/' is the deal, P/Q with P to move), play each to its cycle
   (trick-boundary states, Brent), name the cycle by the bank key (smallest (mover hand, other hand) pair over the cycle,
   compared hand by hand as strings), print distinct keys with their trick count and how many deals reach them.
   Finite games counted on stderr. OpenMP over batches. Build: gcc -O3 -march=native -fopenmp -o cyckeys cyckeys.c */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <omp.h>
#define MAXN 128
#define BATCH (1 << 20)
typedef struct { unsigned char c[2][MAXN]; int n[2]; int p; } S;   /* hands stored top first, linear */
static int pen(int c) { return c == 'J' ? 1 : c == 'Q' ? 2 : c == 'K' ? 3 : (c == 'A' || c == '*') ? 4 : 0; }
static int trick(S *s) {   /* 0 = game over */
    unsigned char pile[MAXN]; int np = 0, battle = 0, to = 1, p = s->p, h0[2] = {0, 0};
    while (to > 0) {
        if (h0[p] >= s->n[p]) return 0;
        int c = s->c[p][h0[p]++]; pile[np++] = c;
        if (c == '-') { if (battle) to--; else p ^= 1; }
        else { battle = 1; to = pen(c); p ^= 1; }
    }
    int w = p ^ 1;
    for (int q = 0; q < 2; q++) { memmove(s->c[q], s->c[q] + h0[q], s->n[q] - h0[q]); s->n[q] -= h0[q]; }
    memcpy(s->c[w] + s->n[w], pile, np); s->n[w] += np; s->p = w; return 1;
}
static int eq(const S *a, const S *b) { return a->p == b->p && a->n[0] == b->n[0] && !memcmp(a->c[0], b->c[0], a->n[0]) && !memcmp(a->c[1], b->c[1], a->n[1]); }
static int hcmp(const unsigned char *x, int nx, const unsigned char *y, int ny) { int m = nx < ny ? nx : ny, r = memcmp(x, y, m); return r ? r : nx - ny; }
/* key of a state: (mover hand, other hand) */
static int kcmp(const S *a, const S *b) {
    int r = hcmp(a->c[a->p], a->n[a->p], b->c[b->p], b->n[b->p]); if (r) return r;
    return hcmp(a->c[a->p ^ 1], a->n[a->p ^ 1], b->c[b->p ^ 1], b->n[b->p ^ 1]); }
/* hash set of keys (string) per thread */
typedef struct { char **k; long *cnt; int *T; long cap, n; } HS;
static unsigned long long hs_h(const char *s) { unsigned long long h = 1469598103934665603ULL; while (*s) h = (h ^ (unsigned char)*s++) * 1099511628211ULL; return h; }
static void hs_add(HS *h, const char *key, int T, long c) {
    if (2 * (h->n + 1) > h->cap) { HS g = {0}; g.cap = h->cap ? 2 * h->cap : 1024; g.k = calloc(g.cap, sizeof(char *)); g.cnt = calloc(g.cap, sizeof(long)); g.T = calloc(g.cap, sizeof(int));
        for (long i = 0; i < h->cap; i++) if (h->k[i]) { unsigned long long x = hs_h(h->k[i]) & (g.cap - 1); while (g.k[x]) x = (x + 1) & (g.cap - 1); g.k[x] = h->k[i]; g.cnt[x] = h->cnt[i]; g.T[x] = h->T[i]; g.n++; }
        free(h->k); free(h->cnt); free(h->T); *h = g; }
    unsigned long long x = hs_h(key) & (h->cap - 1);
    while (h->k[x]) { if (!strcmp(h->k[x], key)) { h->cnt[x] += c; return; } x = (x + 1) & (h->cap - 1); }
    h->k[x] = strdup(key); h->cnt[x] = c; h->T[x] = T; h->n++;
}
static int cyc_key(const char *deal, char *out, int *Tout) {   /* 1 = cycle */
    S s; memset(&s, 0, sizeof s); const char *sl = strchr(deal, '/'); if (!sl) return 0;
    s.n[0] = sl - deal; memcpy(s.c[0], deal, s.n[0]); s.n[1] = strlen(sl + 1); memcpy(s.c[1], sl + 1, s.n[1]); s.p = 0;
    if (s.n[0] + s.n[1] > MAXN) return 0;
    /* Brent */
    S pw = s, t = s; long power = 1, lam = 1;
    if (!trick(&t)) return 0;
    while (!eq(&pw, &t)) { if (power == lam) { pw = t; power *= 2; lam = 0; } if (!trick(&t)) return 0; lam++; if (lam > 2000000) return 0; }
    /* t is on the cycle, period lam: walk it, keep the smallest key */
    S best = t, u = t; for (long i = 1; i < lam; i++) { trick(&u); if (kcmp(&u, &best) < 0) best = u; }
    int k = 0, p = best.p; memcpy(out, best.c[p], best.n[p]); k = best.n[p]; out[k++] = '/'; memcpy(out + k, best.c[p ^ 1], best.n[p ^ 1]); k += best.n[p ^ 1]; out[k] = 0;
    *Tout = (int)lam; return 1;
}
int main(void) {
    static char line[512]; char **buf = malloc(BATCH * sizeof(char *)); long total = 0, fin = 0;
    int nt = omp_get_max_threads(); HS *hs = calloc(nt, sizeof(HS)); double t0 = omp_get_wtime();
    for (;;) {
        long nb = 0;
        while (nb < BATCH && fgets(line, sizeof line, stdin)) {
            if (line[0] == '#') continue; char *tok = strtok(line, " \t\n"), *d = NULL;
            while (tok) { if (strchr(tok, '/')) { d = tok; break; } tok = strtok(NULL, " \t\n"); }
            if (d) buf[nb++] = strdup(d);
        }
        if (!nb) break;
        long f = 0;
        #pragma omp parallel for schedule(dynamic, 256) reduction(+:f)
        for (long i = 0; i < nb; i++) { char key[2 * MAXN]; int T; if (cyc_key(buf[i], key, &T)) hs_add(&hs[omp_get_thread_num()], key, T, 1); else f++; free(buf[i]); }
        total += nb; fin += f;
        long d = 0; for (int q = 0; q < nt; q++) d += hs[q].n;
        fprintf(stderr, "%ld deals, %ld finite, %.0f s, thread-keys %ld\n", total, fin, omp_get_wtime() - t0, d); fflush(stderr);
    }
    HS all = {0}; for (int q = 0; q < nt; q++) for (long i = 0; i < hs[q].cap; i++) if (hs[q].k[i]) hs_add(&all, hs[q].k[i], hs[q].T[i], hs[q].cnt[i]);
    for (long i = 0; i < all.cap; i++) if (all.k[i]) printf("%s %d %ld\n", all.k[i], all.T[i], all.cnt[i]);
    fprintf(stderr, "TOTAL deals %ld finite %ld distinct cycles %ld, %.1f s\n", total, fin, all.n, omp_get_wtime() - t0);
    return 0;
}

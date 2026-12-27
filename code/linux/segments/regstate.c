/* regstate: full-pack class cycles (m0 = 2, J0-free), even sizes 28-52. At every trick boundary the register = the
   SHORT hand's content (exact; ties -> both hands counted). Per size: distinct register contents, share of boundaries
   covered by the top 10 / 100 / 1000 contents, contents new vs smaller sizes and their share; size of the short hand. */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <omp.h>
#define MAXN 72
typedef unsigned long long u64;
typedef struct { unsigned char c[2][MAXN]; int n[2], p; } S;
static int pen(int c) { return c == 'J' ? 1 : c == 'Q' ? 2 : c == 'K' ? 3 : c == 'A' ? 4 : 0; }
static int eq(const S *a, const S *b) { return a->p == b->p && a->n[0] == b->n[0] && !memcmp(a->c[0], b->c[0], a->n[0]) && !memcmp(a->c[1], b->c[1], a->n[1]); }
static int trick(S *s, int *j0) { unsigned char pile[MAXN]; int np = 0, battle = 0, to = 1, p = s->p, h0[2] = {0, 0};
    while (to > 0) { if (h0[p] >= s->n[p]) return 0; int c = s->c[p][h0[p]++]; pile[np++] = c; if (c == '-') { if (battle) to--; else p ^= 1; } else { if (battle && np >= 2 && pile[np - 2] == 'J') *j0 = 1; battle = 1; to = pen(c); p ^= 1; } }
    int w = p ^ 1; for (int r = 0; r < 2; r++) { memmove(s->c[r], s->c[r] + h0[r], s->n[r] - h0[r]); s->n[r] -= h0[r]; } memcpy(s->c[w] + s->n[w], pile, np); s->n[w] += np; s->p = w; return 1; }
static u64 fnv(const unsigned char *s, int n, u64 h) { for (int i = 0; i < n; i++) { h ^= s[i]; h *= 1099511628211ULL; } return h | 1; }
typedef struct { u64 *k; long *v; long cap, n; } HM;
static void put(HM *m, u64 k, long c) { if (m->n * 2 >= m->cap) { HM o = *m; m->cap = m->cap ? m->cap * 2 : 1 << 12; m->k = calloc(m->cap, 8); m->v = calloc(m->cap, 8); m->n = 0;
        for (long i = 0; i < o.cap; i++) if (o.k[i]) put(m, o.k[i], o.v[i]); free(o.k); free(o.v); }
    long i = k & (m->cap - 1); while (m->k[i] && m->k[i] != k) i = (i + 1) & (m->cap - 1); if (!m->k[i]) { m->k[i] = k; m->n++; } m->v[i] += c; }
static long get(const HM *m, u64 k) { if (!m->cap) return 0; long i = k & (m->cap - 1); while (m->k[i] && m->k[i] != k) i = (i + 1) & (m->cap - 1); return m->k[i] ? m->v[i] : 0; }
static int cmpl(const void *a, const void *b) { long x = *(long *)a, y = *(long *)b; return x < y ? 1 : x > y ? -1 : 0; }
static HM R[MAXN]; static long SZ[MAXN][8];
int main(int argc, char **argv) {
    enum { B = 200000 }; char **keys = malloc(B * sizeof(char *)); int *ns = malloc(B * 4);
    for (int f = 1; f < argc; f++) { char cmd[600]; snprintf(cmd, 600, "zcat %s", argv[f]); FILE *z = popen(cmd, "r"); char line[512]; int eof = 0;
        while (!eof) { int nb = 0;
            while (nb < B) { if (!fgets(line, 512, z)) { eof = 1; break; } char key[300], pack[40]; int n;
                if (sscanf(line, "%299s %39s %d", key, pack, &n) < 3 || strcmp(pack, "AAAAJJJJKKKKQQQQ") || n % 2 || n < 28 || n > 52) continue; keys[nb] = strdup(key); ns[nb] = n; nb++; }
            #pragma omp parallel
            { u64 *hs = malloc(20000 * 8); int *ln = malloc(20000 * 4);
              #pragma omp for schedule(dynamic, 64)
              for (int q = 0; q < nb; q++) { S s; memset(&s, 0, sizeof s); char *sl = strchr(keys[q], '/'); s.n[0] = sl - keys[q]; memcpy(s.c[0], keys[q], s.n[0]); s.n[1] = strlen(sl + 1); memcpy(s.c[1], sl + 1, s.n[1]);
                S st = s; int m = 99, j0 = 0, T = 0, nh = 0, bad = 0;
                do { int a = s.n[0] < s.n[1] ? 0 : 1; if (s.n[a] < m) m = s.n[a];
                    if (nh < 19990) { hs[nh] = fnv(s.c[a], s.n[a], 1469598103934665603ULL); ln[nh++] = s.n[a]; }
                    if (!trick(&s, &j0)) { bad = 1; break; } T++; } while (!eq(&s, &st) && T < 400000);
                if (!bad && m == 2 && !j0) {
                    #pragma omp critical
                    { for (int i = 0; i < nh; i++) { put(&R[ns[q]], hs[i], 1); int L = ln[i]; SZ[ns[q]][L <= 2 ? 0 : L <= 4 ? 1 : L <= 8 ? 2 : L <= 12 ? 3 : L <= 20 ? 4 : 5]++; } } }
                free(keys[q]); }
              free(hs); free(ln); } }
        pclose(z); }
    printf("size boundaries distinct-registers top10%% top100%% top1000%% new-vs-smaller (share of boundaries) | short hand size <=2 3-4 5-8 9-12 13-20 21+ (%%)\n");
    HM U = {0};
    for (int n = 28; n <= 52; n += 2) { HM *h = &R[n]; if (!h->n) continue; long *v = malloc(h->n * 8), k = 0, tot = 0, nw = 0, nws = 0;
        for (long i = 0; i < h->cap; i++) if (h->k[i]) { v[k++] = h->v[i]; tot += h->v[i]; if (!get(&U, h->k[i])) { nw++; nws += h->v[i]; } }
        qsort(v, k, 8, cmpl); long c10 = 0, c100 = 0, c1000 = 0; for (long i = 0; i < k; i++) { if (i < 10) c10 += v[i]; if (i < 100) c100 += v[i]; if (i < 1000) c1000 += v[i]; }
        printf("%d %ld %ld %.1f %.1f %.1f %ld (%.2f%%) |", n, tot, k, 100.0 * c10 / tot, 100.0 * c100 / tot, 100.0 * c1000 / tot, nw, 100.0 * nws / tot);
        for (int b = 0; b < 6; b++) printf(" %.1f", 100.0 * SZ[n][b] / tot); printf("\n");
        for (long i = 0; i < h->cap; i++) if (h->k[i]) put(&U, h->k[i], 1); free(v); }
    return 0; }

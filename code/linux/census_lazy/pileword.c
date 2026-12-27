/* pileword PACK N1 N2 files...: play one period of every bank cycle of PACK with size in [N1,N2]; each trick's pile as a
   word in play order ('-' blank, 'J', 'C' = Q/K/A; RANKS=1 keeps Q/K/A). Per class (m0 = 2 / m0 >= 3): distinct words,
   top words (cycles containing, share of tricks), coverage, share of "-J-" tricks per cycle, pile length mod 3. Streams. */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <omp.h>
#define MAXN 72
static int RANKS = 0;
static int pen(int c) { return c == 'J' ? 1 : c == 'Q' ? 2 : c == 'K' ? 3 : c == 'A' ? 4 : 0; }
typedef struct { unsigned char c[2][MAXN]; int n[2]; int p; } S;
static int trick(S *s, char *w) {
    unsigned char pile[MAXN]; int np = 0, battle = 0, to = 1, p = s->p, h0[2] = {0, 0};
    while (to > 0) { if (h0[p] >= s->n[p]) return 0; int c = s->c[p][h0[p]++]; pile[np++] = c;
        if (c == '-') { if (battle) to--; else p ^= 1; } else { battle = 1; to = pen(c); p ^= 1; } }
    int win = p ^ 1;
    for (int q = 0; q < 2; q++) { memmove(s->c[q], s->c[q] + h0[q], s->n[q] - h0[q]); s->n[q] -= h0[q]; }
    memcpy(s->c[win] + s->n[win], pile, np); s->n[win] += np; s->p = win;
    for (int i = 0; i < np; i++) { int c = pile[i]; w[i] = (c == '-' || c == 'J' || RANKS) ? c : 'C'; } w[np] = 0; return np; }
static int eq(const S *a, const S *b) { return a->p == b->p && a->n[0] == b->n[0] && !memcmp(a->c[0], b->c[0], a->n[0]) && !memcmp(a->c[1], b->c[1], a->n[1]); }
#define HB 22
typedef struct { char *w; long cyc[2], occ[2]; } E;
static E *H; static long nH = 0;
static unsigned long hs(const char *s) { unsigned long h = 1469598103934665603UL; while (*s) h = (h ^ (unsigned char)*s++) * 1099511628211UL; return h; }
static E *get(const char *w) { unsigned long i = hs(w) & ((1UL << HB) - 1);
    while (H[i].w) { if (!strcmp(H[i].w, w)) return &H[i]; i = (i + 1) & ((1UL << HB) - 1); }
    H[i].w = strdup(w); nH++; return &H[i]; }
static int cmpo(const void *a, const void *b) { long x = (*(E **)a)->occ[0] + (*(E **)a)->occ[1], y = (*(E **)b)->occ[0] + (*(E **)b)->occ[1]; return x < y ? 1 : x > y ? -1 : 0; }
int main(int argc, char **argv) {
    const char *PACK = argv[1]; int N1 = atoi(argv[2]), N2 = atoi(argv[3]); RANKS = getenv("RANKS") != NULL;
    H = calloc(1UL << HB, sizeof(E));
    long ncyc[2] = {0, 0}, ntr[2] = {0, 0}, lenmod[2][3] = {{0}}, jfrac[2][11] = {{0}}, jj[2] = {0, 0};
    enum { B = 200000 }; char **keys = malloc(B * sizeof(char *)); int nb;
    for (int f = 4; f < argc; f++) { char cmd[600]; snprintf(cmd, 600, "zcat %s", argv[f]); FILE *z = popen(cmd, "r"); char line[512]; int eof = 0;
        while (!eof) { nb = 0;
            while (nb < B) { if (!fgets(line, 512, z)) { eof = 1; break; } char key[300], pack[40]; int n;
                if (sscanf(line, "%299s %39s %d", key, pack, &n) != 3 || strcmp(pack, PACK) || n < N1 || n > N2) continue; keys[nb++] = strdup(key); }
            #pragma omp parallel for schedule(dynamic, 64)
            for (int q = 0; q < nb; q++) {
                S s; memset(&s, 0, sizeof s); char *sl = strchr(keys[q], '/'); s.n[0] = sl - keys[q]; memcpy(s.c[0], keys[q], s.n[0]);
                s.n[1] = strlen(sl + 1); memcpy(s.c[1], sl + 1, s.n[1]); s.p = 0;
                S st = s; int m = 999, T = 0, nw = 0, nj = 0; long lm[3] = {0, 0, 0}; static __thread char ws[512][MAXN]; char w[MAXN];
                do { for (int h = 0; h < 2; h++) if (s.n[h] < m) m = s.n[h];
                    int L = trick(&s, w); if (!L) break; T++; lm[L % 3]++; if (!strcmp(w, "-J-")) nj++;
                    int d = 0; for (int i = 0; i < nw; i++) if (!strcmp(ws[i], w)) { d = 1; break; } if (!d && nw < 512) strcpy(ws[nw++], w);
                    if (nw >= 512) break;
                    /* occurrences are merged below via a second pass over ws counts: keep it simple, count per trick */
                } while (!eq(&s, &st) && T < 400000);
                int cl = m >= 3;
                /* second play for occurrence counts per word */
                S s2; memset(&s2, 0, sizeof s2); s2.n[0] = s.n[0]; (void)s2;
                long occ[512] = {0}; S r = st; for (int t = 0; t < T; t++) { trick(&r, w); for (int i = 0; i < nw; i++) if (!strcmp(ws[i], w)) { occ[i]++; break; } }
                #pragma omp critical
                { ncyc[cl]++; ntr[cl] += T; for (int k = 0; k < 3; k++) lenmod[cl][k] += lm[k]; if (T) jfrac[cl][(10 * nj) / T]++; jj[cl] += nj;
                  for (int i = 0; i < nw; i++) { E *e = get(ws[i]); e->cyc[cl]++; e->occ[cl] += occ[i]; } }
                free(keys[q]);
            }
            fprintf(stderr, "%ld + %ld cycles, %ld words\n", ncyc[0], ncyc[1], nH);
        }
        pclose(z); }
    for (int cl = 0; cl < 2; cl++) {
        printf("== class %s: %ld cycles, %ld tricks; \"-J-\" tricks %.1f%%; pile length mod 3: 0 %.1f%%, 1 %.1f%%, 2 %.1f%%\n", cl ? "m0>=3" : "m0=2",
            ncyc[cl], ntr[cl], 100.0 * jj[cl] / (ntr[cl] + !ntr[cl]), 100.0 * lenmod[cl][0] / (ntr[cl] + !ntr[cl]), 100.0 * lenmod[cl][1] / (ntr[cl] + !ntr[cl]), 100.0 * lenmod[cl][2] / (ntr[cl] + !ntr[cl]));
        printf("   cycles by share of \"-J-\" tricks (0-10%%, ..., 90-100%%, 100%%):"); for (int k = 0; k < 11; k++) printf(" %ld", jfrac[cl][k]); printf("\n"); }
    E **L = malloc(nH * sizeof(E *)); long k = 0; for (unsigned long i = 0; i < (1UL << HB); i++) if (H[i].w) L[k++] = &H[i];
    qsort(L, k, sizeof(E *), cmpo);
    long tot = ntr[0] + ntr[1], acc = 0; int c90 = -1, c99 = -1, c999 = -1;
    for (long i = 0; i < k; i++) { acc += L[i]->occ[0] + L[i]->occ[1]; if (c90 < 0 && acc >= 0.9 * tot) c90 = i + 1; if (c99 < 0 && acc >= 0.99 * tot) c99 = i + 1; if (c999 < 0 && acc >= 0.999 * tot) c999 = i + 1; }
    printf("distinct pile words: %ld; words covering 90%% / 99%% / 99.9%% of all tricks: %d / %d / %d\n", k, c90, c99, c999);
    printf("%-28s %7s %7s %10s %10s\n", "word", "occ%", "cum%", "cyc(m0=2)", "cyc(m0>=3)"); acc = 0;
    for (long i = 0; i < k && i < (getenv("ALL") ? k : 60); i++) { long o = L[i]->occ[0] + L[i]->occ[1]; acc += o; printf("%-28s %7.3f %7.2f %10ld %10ld\n", L[i]->w, 100.0 * o / tot, 100.0 * acc / tot, L[i]->cyc[0], L[i]->cyc[1]); }
    return 0; }

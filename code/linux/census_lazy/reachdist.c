/* reachfeat PACK N1 N2 files...: per bank cycle (one period): CL = court-led tricks (first card a court), OD = tricks
   whose opening is not 1 mod 3 (court-led included), NJ = tricks won by Q/K/A, T = period, m0. Per size x reach:
   share of cycles with CL >= 1, NJ >= 1, OD >= 1; histogram of CL (0,1,2,3,4+); mean CL/T; m0 classes. */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <omp.h>
#define MAXN 72
static int pen(int c) { return c == 'J' ? 1 : c == 'Q' ? 2 : c == 'K' ? 3 : c == 'A' ? 4 : 0; }
typedef struct { unsigned char c[2][MAXN]; int n[2]; int p; } S;
static int trick(S *s, char *w) {
    unsigned char pile[MAXN]; int np = 0, battle = 0, to = 1, p = s->p, h0[2] = {0, 0};
    while (to > 0) { if (h0[p] >= s->n[p]) return 0; int c = s->c[p][h0[p]++]; pile[np++] = c;
        if (c == '-') { if (battle) to--; else p ^= 1; } else { battle = 1; to = pen(c); p ^= 1; } }
    int win = p ^ 1;
    for (int q = 0; q < 2; q++) { memmove(s->c[q], s->c[q] + h0[q], s->n[q] - h0[q]); s->n[q] -= h0[q]; }
    memcpy(s->c[win] + s->n[win], pile, np); s->n[win] += np; s->p = win; memcpy(w, pile, np); w[np] = 0; return np; }
static int eq(const S *a, const S *b) { return a->p == b->p && a->n[0] == b->n[0] && !memcmp(a->c[0], b->c[0], a->n[0]) && !memcmp(a->c[1], b->c[1], a->n[1]); }
typedef struct { long d[10]; long n, cl1, nj1, od1, h[5], m2; double clt; long Tsum; } A;
int main(int argc, char **argv) {
    const char *PACK = argv[1]; int N1 = atoi(argv[2]), N2 = atoi(argv[3]);
    static A R[MAXN][3];
    enum { B = 200000 }; char **keys = malloc(B * sizeof(char *)); int *ns = malloc(B * sizeof(int)), *rs = malloc(B * sizeof(int)); int nb;
    for (int f = 4; f < argc; f++) { char cmd[600]; snprintf(cmd, 600, "zcat %s", argv[f]); FILE *z = popen(cmd, "r"); char line[512]; int eof = 0;
        while (!eof) { nb = 0;
            while (nb < B) { if (!fgets(line, 512, z)) { eof = 1; break; } char key[300], pack[40], re[40] = "?"; int n, t;
                int k = sscanf(line, "%299s %39s %d %d %39s", key, pack, &n, &t, re); if (k < 3 || strcmp(pack, PACK) || n < N1 || n > N2) continue;
                keys[nb] = strdup(key); ns[nb] = n; rs[nb] = !strcmp(re, "yes") ? 0 : !strcmp(re, "no") ? 1 : 2; nb++; }
            #pragma omp parallel for schedule(dynamic, 64)
            for (int q = 0; q < nb; q++) {
                S s; memset(&s, 0, sizeof s); char *sl = strchr(keys[q], '/'); s.n[0] = sl - keys[q]; memcpy(s.c[0], keys[q], s.n[0]);
                s.n[1] = strlen(sl + 1); memcpy(s.c[1], sl + 1, s.n[1]); s.p = 0;
                S st = s; int m = 999, T = 0, cl = 0, od = 0, nj = 0; char w[MAXN]; static __thread unsigned char isj[400001], iscl[400001];
                do { for (int h = 0; h < 2; h++) if (s.n[h] < m) m = s.n[h]; isj[T] = (s.n[0] == 2 || s.n[1] == 2);
                    int L = trick(&s, w); iscl[T] = 0; if (!L) break; T++; int op = 0; while (op < L && w[op] == '-') op++;
                    if (op == 0) { cl++; iscl[T - 1] = 1; } if (op % 3 != 1) od++; int b = 0; while (b < L && w[L - 1 - b] == '-') b++; if (w[L - 1 - b] != 'J') nj++;
                } while (!eq(&s, &st) && T < 400000);
                int dmin = 999; if (cl) for (int t = 0; t < T; t++) if (isj[t]) { int d = 0; while (d < T && !iscl[(t + d) % T]) d++; if (d < dmin) dmin = d; }
                #pragma omp critical
                { R[ns[q]][rs[q]].d[dmin < 8 ? dmin : dmin == 999 ? 9 : 8]++; A *a = &R[ns[q]][rs[q]]; a->n++; a->cl1 += cl > 0; a->nj1 += nj > 0; a->od1 += od > 0; a->h[cl < 4 ? cl : 4]++; a->clt += T ? (double)cl / T : 0; a->Tsum += T; a->m2 += m == 2; }
                free(keys[q]);
            }
        }
        pclose(z); }
    const char *RN[3] = {"yes", "no", "?"};
    printf("min distance (tricks) from a J- boundary to the next court-led trick: 0 1 2 3 4 5 6 7 8+ none\n");
    for (int n = 0; n < MAXN; n++) for (int r = 0; r < 3; r++) { A *a = &R[n][r]; if (!a->n || n < 36) continue; printf("%4d %-4s %9ld  ", n, RN[r], a->n); for (int k = 0; k < 10; k++) printf(" %5.1f%%", 100.0 * a->d[k] / a->n); printf("\n"); }
    return 0;
    printf("size reach   cycles  court-led>=1  QKA-win>=1  opening!=1mod3>=1   court-led per period: 0 / 1 / 2 / 3 / 4+    mean CL/T  mean T  m0=2\n");
    for (int n = 0; n < MAXN; n++) for (int r = 0; r < 3; r++) { A *a = &R[n][r]; if (!a->n) continue;
        printf("%4d %-4s %9ld   %6.1f%%      %6.1f%%     %6.1f%%            %6.1f%% %6.1f%% %6.1f%% %6.1f%% %6.1f%%   %6.3f  %6.1f  %5.1f%%\n", n, RN[r], a->n,
            100.0 * a->cl1 / a->n, 100.0 * a->nj1 / a->n, 100.0 * a->od1 / a->n, 100.0 * a->h[0] / a->n, 100.0 * a->h[1] / a->n, 100.0 * a->h[2] / a->n, 100.0 * a->h[3] / a->n, 100.0 * a->h[4] / a->n,
            a->clt / a->n, (double)a->Tsum / a->n, 100.0 * a->m2 / a->n); }
    return 0; }

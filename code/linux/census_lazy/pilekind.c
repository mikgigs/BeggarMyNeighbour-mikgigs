/* pilerule PACK N1 N2 files...: per bank cycle (one period) check the pile rules
   R1 every pile opens with 1 mod 3 blanks;  R2 every pile ends "J-" (a Jack wins);  R3 a pile opening with exactly one
   blank never has its first court answered at once. Per size x class (m0 = 2 / >= 3) x reach: cycles obeying all, and
   breaking R1 / R2 / R3. Breaking cycles to stdout lines "BREAK n m0 reach rules T key word1 word2 ..." (first 3 bad words). */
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
static int rules(const char *w) {   /* bitmask of broken rules */
    int L = strlen(w), op = 0, r = 0; while (op < L && w[op] == '-') op++;
    if (op % 3 != 1) r |= 1;
    if (!(L >= 2 && w[L - 2] == 'J' && w[L - 1] == '-')) r |= 2;
    if (op == 1 && op + 1 < L && w[op + 1] != '-') r |= 4;
    return r; }
int main(int argc, char **argv) {
    const char *PACK = argv[1]; int N1 = atoi(argv[2]), N2 = atoi(argv[3]);
    static long C[MAXN][2][3][5]; static long G[3][4][5][3];   /* opening (0,1 mod 3, 2), winner J/Q/K/A, first-card kind..., reach: cycles containing */   /* n, class, reach(yes/no/other), [all, ok, R1, R2, R3] */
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
                S st = s; int m = 999, T = 0, br = 0, nbw = 0; char w[MAXN], bad[3][MAXN]; int seen[3][4] = {{0}};
                do { for (int h = 0; h < 2; h++) if (s.n[h] < m) m = s.n[h];
                    if (!trick(&s, w)) break; T++; { int L = strlen(w), op = 0; while (op < L && w[op] == '-') op++; int wc = w[L - 1 - 0] == '-' ? 0 : 0; int b = 0; while (b < L && w[L - 1 - b] == '-') b++; int c = w[L - 1 - b]; wc = c == 'J' ? 0 : c == 'Q' ? 1 : c == 'K' ? 2 : 3; seen[op == 0 ? 0 : op % 3 == 1 ? 1 : 2][wc] = 1; } int r = rules(w); if (r) { br |= r; if (nbw < 3) { int d = 0; for (int i = 0; i < nbw; i++) if (!strcmp(bad[i], w)) d = 1; if (!d) strcpy(bad[nbw++], w); } }
                } while (!eq(&s, &st) && T < 400000);
                int cl = m >= 3;
                #pragma omp critical
                { for (int a = 0; a < 3; a++) for (int b = 0; b < 4; b++) if (seen[a][b]) G[a][b][0][rs[q]]++; long *c = C[ns[q]][cl][rs[q]]; c[0]++; if (!br) c[1]++; for (int b = 0; b < 3; b++) if (br >> b & 1) c[2 + b]++;
                  if (br) { printf("BREAK %d %d %d %d%d%d %d %s", ns[q], m, rs[q], br & 1, br >> 1 & 1, br >> 2 & 1, T, keys[q]); for (int i = 0; i < nbw; i++) printf(" %s", bad[i]); printf("\n"); } }
                free(keys[q]);
            }
        }
        pclose(z); }
    const char *RN[3] = {"yes", "no", "?"};
    { const char *OP[3] = {"opening 0 (court-led)", "opening 1 mod 3", "opening other"}; const char *WN = "JQKA"; long tot[3] = {0, 0, 0};
      for (int n = 0; n < MAXN; n++) for (int cl = 0; cl < 2; cl++) for (int r = 0; r < 3; r++) tot[r] += C[n][cl][r][0];
      fprintf(stderr, "cycles containing a pile of the kind (share of reachable / unreachable / unknown cycles):\n");
      for (int a = 0; a < 3; a++) for (int b = 0; b < 4; b++) fprintf(stderr, "  %-22s %c wins: %6.2f%% %6.2f%% %6.2f%%\n", OP[a], WN[b], 100.0 * G[a][b][0][0] / tot[0], 100.0 * G[a][b][0][1] / tot[1], 100.0 * G[a][b][0][2] / tot[2]); }
    fprintf(stderr, "size class reach   cycles    obey-all   break-R1  break-R2  break-R3\n");
    for (int n = 0; n < MAXN; n++) for (int cl = 0; cl < 2; cl++) for (int r = 0; r < 3; r++) { long *c = C[n][cl][r]; if (!c[0]) continue;
        fprintf(stderr, "%4d %s %-4s %9ld %9ld (%5.1f%%) %8ld %8ld %8ld\n", n, cl ? "m0>=3" : "m0=2 ", RN[r], c[0], c[1], 100.0 * c[1] / c[0], c[2], c[3], c[4]); }
    return 0; }

/* End-of-hand patterns of the canonical long hand on the bank (2026-12-07).
   For every bank cycle of pack PACK (argv[1]): play one period, find the census-canonical position (smallest min hand,
   then smallest "leader/other" string). Keep cycles with m0 = 2 and J0-free (no Jack answered at once by a court).
   For the long hand, drop the 2-card tail and write the last 4 / 6 / 8 cards with Q/K/A = C.
   Per size: cycles, the number of distinct end patterns, "J-" right before the tail, the 4-card patterns with counts.
   Usage: endbank PACK bank_*.txt.gz */
#include <stdio.h>
#include <string.h>
#include <stdlib.h>
#define CAP 256
#define NP 4096
static int pen(char c) { return c == 'J' ? 1 : c == 'Q' ? 2 : c == 'K' ? 3 : c == 'A' ? 4 : 0; }
typedef struct { char c[CAP]; int h, n; } Q;
static void push(Q *q, char x) { q->c[(q->h + q->n++) % CAP] = x; }
static char pop(Q *q) { char x = q->c[q->h]; q->h = (q->h + 1) % CAP; q->n--; return x; }
static void str(Q *q, char *s) { for (int i = 0; i < q->n; i++) s[i] = q->c[(q->h + i) % CAP]; s[q->n] = 0; }
static char cls(char c) { return c == '-' ? '-' : c == 'J' ? 'J' : 'C'; }
typedef struct { char p[12]; long c; } PE;
static PE pat[80][3][NP]; static int npat[80][3];
static void add(int n, int k, const char *s) {
    for (int i = 0; i < npat[n][k]; i++) if (!strcmp(pat[n][k][i].p, s)) { pat[n][k][i].c++; return; }
    if (npat[n][k] < NP) { strcpy(pat[n][k][npat[n][k]].p, s); pat[n][k][npat[n][k]++].c = 1; }
}
int main(int argc, char **argv) {
    static long cyc[80], j0[80], jbt[80], jj[80];
    const char *PACK = argv[1];
    for (int f = 2; f < argc; f++) {
        char cmd[600]; snprintf(cmd, sizeof cmd, "zcat %s", argv[f]); FILE *z = popen(cmd, "r"); char line[512];
        while (fgets(line, sizeof line, z)) {
            char key[200], pack[40]; int n; if (sscanf(line, "%199s %39s %d", key, pack, &n) != 3) continue;
            if (strcmp(pack, PACK) || n >= 80) continue;
            char *sl = strchr(key, '/'); *sl = 0; Q h[2]; h[0].h = h[0].n = h[1].h = h[1].n = 0;
            for (char *c = key; *c; c++) push(&h[0], *c); for (char *c = sl + 1; *c; c++) push(&h[1], *c);
            char a0[CAP], b0[CAP]; strcpy(a0, key); strcpy(b0, sl + 1);
            int p = 0, ok = 0, bm = 1 << 30, isj0 = 0; char best[2 * CAP + 2] = "", bl[CAP], bo[CAP];
            for (int t = 0; t < 200000; t++) {
                char x[CAP], y[CAP], s[2 * CAP + 2]; str(&h[p], x); str(&h[p ^ 1], y);
                int m = h[0].n < h[1].n ? h[0].n : h[1].n;
                snprintf(s, sizeof s, "%s/%s", x, y);
                if (m < bm || (m == bm && strcmp(s, best) < 0)) { bm = m; strcpy(best, s); strcpy(bl, x); strcpy(bo, y); }
                char pile[CAP]; int np = 0, battle = 0, tp = 1, q = p, dead = 0;
                while (tp > 0) { if (!h[q].n) { dead = 1; break; } char c = pop(&h[q]); pile[np++] = c;
                    if (c == '-') { if (battle) tp--; else q ^= 1; } else { battle = 1; tp = pen(c); q ^= 1; } }
                if (dead) break;
                for (int k = 0; k + 1 < np; k++) if (pile[k] == 'J' && pile[k + 1] != '-') isj0 = 1;
                q ^= 1; for (int k = 0; k < np; k++) push(&h[q], pile[k]); p = q;
                if (p == 0) { str(&h[0], x); str(&h[1], y); if (!strcmp(x, a0) && !strcmp(y, b0)) { ok = 1; break; } }
            }
            if (!ok || bm != 2) continue;
            if (isj0) { j0[n]++; continue; }
            cyc[n]++;
            int L = strlen(bl) - 2;                       /* long hand without its 2-card tail */
            if (L >= 2 && bl[L - 2] == 'J' && bl[L - 1] == '-') jbt[n]++;
            for (int i = 0; i + 1 < (int)strlen(bl); i++) if (bl[i] == 'J' && bl[i + 1] != '-') jj[n]++;
            int ks[3] = {4, 6, 8};
            for (int k = 0; k < 3; k++) { if (L < ks[k]) continue; char s[12]; for (int i = 0; i < ks[k]; i++) s[i] = cls(bl[L - ks[k] + i]); s[ks[k]] = 0; add(n, k, s); }
        }
        pclose(z);
    }
    printf("pack %s, canonical long hand, m0 = 2, J0-free; end = last cards before the 2-card tail, C = Q/K/A\n", PACK);
    printf("size cycles J0-cycles(m0=2) | #end4 #end6 #end8 | 'J-' before tail | J followed by a court in the hand\n");
    for (int n = 0; n < 80; n++) if (cyc[n] || j0[n])
        printf("%d %ld %ld | %d %d %d | %ld | %ld\n", n, cyc[n], j0[n], npat[n][0], npat[n][1], npat[n][2], jbt[n], jj[n]);
    for (int n = 0; n < 80; n++) if (cyc[n]) { printf("n=%d end4:", n); for (int i = 0; i < npat[n][0]; i++) printf(" %s:%ld", pat[n][0][i].p, pat[n][0][i].c); printf("\n"); }
    /* union of end4 / end6 over all sizes, with the first size each appears */
    for (int k = 0; k < 2; k++) { printf("end%d first size:", k ? 6 : 4); char seen[NP][12]; int ns = 0;
        for (int n = 0; n < 80; n++) for (int i = 0; i < npat[n][k]; i++) { int f = 0; for (int j = 0; j < ns; j++) if (!strcmp(seen[j], pat[n][k][i].p)) f = 1;
            if (!f && ns < NP) { strcpy(seen[ns++], pat[n][k][i].p); printf(" %s@%d", pat[n][k][i].p, n); } }
        printf("  (total %d)\n", ns); }
    return 0;
}

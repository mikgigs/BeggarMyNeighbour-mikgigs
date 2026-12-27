/* tailcheck PACK N1 N2 files...: for bank cycles with m0 >= 3 (m0 = smallest hand over one period), the tail of every
   smallest hand: the last court and the blanks after it (J- / Q-- / K--- / A----, or other). Per size and m0: cycles where
   all smallest hands end in J-, some do, none do; and the tail kinds seen. */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <omp.h>
#define MAXN 72
static int pen(int c) { return c == 'J' ? 1 : c == 'Q' ? 2 : c == 'K' ? 3 : c == 'A' ? 4 : 0; }
typedef struct { unsigned char c[2][MAXN]; int n[2]; int p; } S;
static int trick(S *s) {
    unsigned char pile[MAXN]; int np = 0, battle = 0, to = 1, p = s->p, h0[2] = {0, 0};
    while (to > 0) { if (h0[p] >= s->n[p]) return 0; int c = s->c[p][h0[p]++]; pile[np++] = c;
        if (c == '-') { if (battle) to--; else p ^= 1; } else { battle = 1; to = pen(c); p ^= 1; } }
    int w = p ^ 1;
    for (int q = 0; q < 2; q++) { memmove(s->c[q], s->c[q] + h0[q], s->n[q] - h0[q]); s->n[q] -= h0[q]; }
    memcpy(s->c[w] + s->n[w], pile, np); s->n[w] += np; s->p = w; return 1; }
static int eq(const S *a, const S *b) { return a->p == b->p && a->n[0] == b->n[0] && !memcmp(a->c[0], b->c[0], a->n[0]) && !memcmp(a->c[1], b->c[1], a->n[1]); }
static int gram(const unsigned char *h, int L) {   /* 1 = obeys: C then - or J; inner J then --; ends J- */
    if (L < 2 || h[L-2] != 'J' || h[L-1] != '-') return 0;
    for (int i = 0; i < L - 2; i++) { int c = h[i]; if (c == '-') continue;
        if (c == 'J') { if (i + 2 >= L || h[i+1] != '-' || h[i+2] != '-') return 0; }
        else if (i + 1 >= L || (h[i+1] != '-' && h[i+1] != 'J')) return 0; }
    for (int i = 0; i < L; i++) if (h[i] == '-') { if (i == 0) return 0; if (h[i-1] != '-') continue; if (i >= 2 && h[i-2] == 'J') continue; return 0; }
    return 1; }
static int tail(const unsigned char *h, int L) {   /* 0 J,1 Q,2 K,3 A when the hand ends court + pen blanks, else 4 */
    int b = 0; while (b < L && h[L - 1 - b] == '-') b++; if (b == L) return 4; int c = h[L - 1 - b];
    if (pen(c) != b) return 4; return c == 'J' ? 0 : c == 'Q' ? 1 : c == 'K' ? 2 : 3; }
int main(int argc, char **argv) {
    const char *PACK = argv[1]; int N1 = atoi(argv[2]), N2 = atoi(argv[3]);
    static long R[MAXN][MAXN][3], TK[MAXN][MAXN][5];   /* [n][m0] */
    char **keys = NULL; int *ns = NULL; long nk = 0, kc = 0;
    for (int f = 4; f < argc; f++) { char cmd[600]; snprintf(cmd, 600, "zcat %s", argv[f]); FILE *z = popen(cmd, "r"); char line[512];
        while (fgets(line, 512, z)) { char key[300], pack[40]; int n; if (sscanf(line, "%299s %39s %d", key, pack, &n) != 3) continue;
            if (strcmp(pack, PACK) || n < N1 || n > N2) continue;
            if (nk == kc) { kc = kc ? 2 * kc : 4096; keys = realloc(keys, kc * sizeof(char *)); ns = realloc(ns, kc * sizeof(int)); }
            keys[nk] = strdup(key); ns[nk++] = n; }
        pclose(z); }
    fprintf(stderr, "%ld cycles\n", nk);
    #pragma omp parallel for schedule(dynamic, 256)
    for (long q = 0; q < nk; q++) {
        S s; memset(&s, 0, sizeof s); char *sl = strchr(keys[q], '/'); s.n[0] = sl - keys[q]; memcpy(s.c[0], keys[q], s.n[0]);
        s.n[1] = strlen(sl + 1); memcpy(s.c[1], sl + 1, s.n[1]); s.p = 0;
        S st = s; int m = 999, kinds = 0; long T = 0;
        do { for (int h = 0; h < 2; h++) { int L = s.n[h]; if (L < m) { m = L; kinds = 0; } if (L == m) kinds |= gram(s.c[h], L) ? 1 : 2; }
            if (!trick(&s)) break; T++; } while (!eq(&s, &st) && T < 400000);
        if (m < 3) continue;
        int r = kinds == 1 ? 0 : (kinds & 1) ? 1 : 2;   /* all obey / some / none */
        #pragma omp critical
        { R[ns[q]][m][r]++; for (int t = 0; t < 5; t++) if (kinds >> t & 1) TK[ns[q]][m][t]++; }
    }
    printf("size m0  allG  someG  noG     | cycles with a smallest hand ending J- Q-- K--- A---- other\n");
    for (int n = 0; n < MAXN; n++) for (int m = 3; m < MAXN; m++) if (R[n][m][0] + R[n][m][1] + R[n][m][2])
        printf("%4d %3d %6ld %6ld %5ld   | %6ld %5ld %5ld %5ld %5ld\n", n, m, R[n][m][0], R[n][m][1], R[n][m][2], TK[n][m][0], TK[n][m][1], TK[n][m][2], TK[n][m][3], TK[n][m][4]);
    return 0; }

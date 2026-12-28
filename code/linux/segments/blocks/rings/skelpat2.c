/* skelpat2 (MAXC 128): skelpat + 7th column = the INPUT position with its free courts written * .
   skelpat.c - skeleton and pattern of BMN cycles (paper 2 definitions), C/OpenMP.
   Input lines: "KEY [REACH]" or "C KEY" (census lists); KEY = a position on the cycle, P/Q, P moves first.
   Plays the cycle with labelled cards until the labelled position returns (so every court's role is seen).
   A court is free if it never ends a trick. Output, one line per input cycle:
     n  canon_key  tricks  reach  skeleton  pattern
   canon_key = least P/Q string on the cycle (as in the cycle bank); skeleton = least position string with the free
   courts written '*'; pattern = skeleton with the blanks removed. Lines that do not cycle are reported on stderr.
   Build: gcc -O2 -fopenmp -o skelpat skelpat.c      Usage: skelpat THREADS < keys > out */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <omp.h>

#define MAXC 128
#define MAXPOS 200000
#define MAXSTEPS 200000000L
static int pen(char c) { return c == 'J' ? 1 : c == 'Q' ? 2 : c == 'K' ? 3 : c == 'A' ? 4 : 0; }

typedef struct { int a[2][MAXC], len[2], lead; } St;   /* hands as card ids, top first */

/* one trick from state s; returns id of the winning court, or -1 if the game ends */
static int trick(St *s, const char *rk) {
    int pile[MAXC], np = 0, p = s->lead, need = 0, court = -1;
    int h0[2] = {0, 0};
    for (;;) {
        if (h0[p] >= s->len[p]) return -1;
        int c = s->a[p][h0[p]++]; pile[np++] = c;
        int v = pen(rk[c]);
        if (v) { court = c; need = v; p ^= 1; continue; }
        if (need) {
            if (--need == 0) {                       /* paid in full: the court's owner wins */
                int w = p ^ 1;
                for (int q = 0; q < 2; q++) { memmove(s->a[q], s->a[q] + h0[q], (s->len[q] - h0[q]) * sizeof(int)); s->len[q] -= h0[q]; }
                memcpy(s->a[w] + s->len[w], pile, np * sizeof(int)); s->len[w] += np; s->lead = w;
                return court;
            }
        } else p ^= 1;
    }
}
static void str(const St *s, const char *rk, const char *freem, char *o) {
    int k = 0;
    for (int q = 0; q < 2; q++) {
        int h = q ? s->lead ^ 1 : s->lead;
        for (int i = 0; i < s->len[h]; i++) { int c = s->a[h][i]; o[k++] = freem && freem[c] ? '*' : rk[c]; }
        if (!q) o[k++] = '/';
    }
    o[k] = 0;
}
static int same(const St *x, const St *y) {
    if (x->lead != y->lead) return 0;
    for (int q = 0; q < 2; q++) { if (x->len[q] != y->len[q] || memcmp(x->a[q], y->a[q], x->len[q] * sizeof(int))) return 0; }
    return 1;
}

int main(int argc, char **argv) {
    int th = argc > 1 ? atoi(argv[1]) : 4;
    size_t cap = 1 << 20, n = 0; char **L = malloc(cap * sizeof(char *)); char buf[512];
    while (fgets(buf, sizeof buf, stdin)) {
        if (buf[0] == '#' || buf[0] == '\n') continue;
        if (n == cap) { cap *= 2; L = realloc(L, cap * sizeof(char *)); }
        buf[strcspn(buf, "\n")] = 0; L[n++] = strdup(buf);
    }
    char **out = calloc(n, sizeof(char *));
    omp_set_num_threads(th);
    #pragma omp parallel for schedule(dynamic, 256)
    for (size_t i = 0; i < n; i++) {
        char key[256], reach[32] = "-", rk[MAXC], *t = L[i];
        if (t[0] == 'C' && t[1] == ' ') { sscanf(t + 2, "%127s", key); strcpy(reach, "census"); }
        else if (sscanf(t, "%127s %31s", key, reach) < 1) continue;
        St s0; s0.lead = 0; s0.len[0] = s0.len[1] = 0; int nc = 0, q = 0;
        for (char *c = key; *c; c++) { if (*c == '/') { q = 1; continue; } rk[nc] = *c; s0.a[q][s0.len[q]++] = nc++; }
        char *won = calloc(nc, 1);
        St *pos = malloc(sizeof(St) * 4096); int npos = 0, capp = 4096, T = 0, ok = 1;
        St s = s0; char a[256], b[256], start[256]; str(&s0, rk, NULL, start);
        long steps = 0;      /* positions are stored for one rank period only: the free set is invariant under the
                                label permutation of a rank period, so the starred strings repeat with period T */
        for (;;) {
            if (!T) { if (npos == capp) { capp *= 2; pos = realloc(pos, sizeof(St) * capp); } pos[npos++] = s; }
            int w = trick(&s, rk); steps++;
            if (w < 0 || npos > MAXPOS || steps > MAXSTEPS) { ok = 0; break; }
            won[w] = 1;
            if (!T) { str(&s, rk, NULL, a); if (!strcmp(a, start)) T = npos; }
            if (same(&s, &s0)) break;
        }
        if (!ok || !T) { fprintf(stderr, "no cycle: %s\n", key); free(won); free(pos); continue; }
        char *freem = calloc(nc, 1);
        for (int c = 0; c < nc; c++) freem[c] = pen(rk[c]) && !won[c];
        char best[256] = "", sk[256] = "";
        for (int k = 0; k < npos; k++) {
            str(&pos[k], rk, NULL, a); if (!best[0] || strcmp(a, best) < 0) strcpy(best, a);
            str(&pos[k], rk, freem, b); if (!sk[0] || strcmp(b, sk) < 0) strcpy(sk, b);
        }
        char pat[256]; int m = 0; for (char *c = sk; *c; c++) if (*c != '-') pat[m++] = *c; pat[m] = 0;
        char st0[256]; str(&s0, rk, freem, st0);
        char line[800]; snprintf(line, sizeof line, "%d %s %d %s %s %s %s", nc, best, T, reach, sk, pat, st0);
        out[i] = strdup(line);
        free(won); free(freem); free(pos);
    }
    for (size_t i = 0; i < n; i++) if (out[i]) puts(out[i]);
    return 0;
}

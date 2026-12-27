/* Random spacings of a court word. stdin lines "WORD N" (WORD like ******J******JJ/J, * = free Q/K/A).
   For each line: S samples: lead gap of each hand 0-3, gap after each * 0/1/2 (prob .3/.55/.15), the remaining blanks
   spread at random over the gaps after the Jacks (each Jack at least 1); * filled with a random Q/K/A order;
   first hand leads. Games still running after 20000 tricks: print "start<TAB>end-state p".  Usage: jspace S SEED */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#define CAP 128
typedef struct { char c[CAP]; int h, n; } Q;
static void push(Q *q, char x) { q->c[(q->h + q->n++) % CAP] = x; }
static char pop(Q *q) { char x = q->c[q->h]; q->h = (q->h + 1) % CAP; q->n--; return x; }
static int pen(char c) { return c == 'J' ? 1 : c == 'Q' ? 2 : c == 'K' ? 3 : c == 'A' ? 4 : 0; }
static unsigned long long rs;
static unsigned rnd(void) { rs ^= rs << 13; rs ^= rs >> 7; rs ^= rs << 17; return (unsigned)(rs >> 11); }
int main(int argc, char **argv) {
    long S = atol(argv[1]); rs = 0x2545F4914F6CDD1DULL ^ (unsigned long long)atol(argv[2]) * 0x9E3779B97F4A7C15ULL;
    char w[64]; int N;
    while (scanf("%63s %d", w, &N) == 2) {
        int L = strlen(w), nc = 0, nj = 0, ns = 0; for (int i = 0; i < L; i++) { if (w[i] != '/') nc++; if (w[i] == 'J') nj++; if (w[i] == '*') ns++; }
        int bl = N - nc; if (bl < nj) continue;
        int sidx[16], nsx = 0; for (int i = 0; i < L; i++) if (w[i] == '*') sidx[nsx++] = i;
        int jix[16], k = 0; for (int i = 0; i < L; i++) if (w[i] == 'J') jix[k++] = i;
        long total = 1; for (int i = 0; i < nsx; i++) total *= 3;
        for (long code = 0; code < total * 16; code++) {
            int gap[64] = {0}; long c2 = code; int lead[2] = {c2 % 4, (c2 / 4) % 4}; c2 /= 16; int used = lead[0] + lead[1];
            for (int i = 0; i < nsx; i++) { gap[sidx[i]] = c2 % 3; c2 /= 3; used += gap[sidx[i]]; }
            int rem = bl - used - nj; if (rem < 0) continue;
            /* every composition of rem over the nj Jacks (each Jack at least 1) */
            int comp[16] = {0}; comp[nj - 1] = rem;
            while (1) {
                for (int i = 0; i < nj; i++) gap[jix[i]] = 1 + comp[i];
            char cs[12] = {'A','A','A','A','K','K','K','K','Q','Q','Q','Q'};
            for (int i = ns - 1; i > 0; i--) { int j = rnd() % (i + 1); char t = cs[i]; cs[i] = cs[j]; cs[j] = t; }
            char st[160]; int m = 0, ci = 0;
            for (int i = 0; i < lead[0]; i++) st[m++] = '-';
            for (int i = 0; i < L; i++) {
                if (w[i] == '/') { st[m++] = '/'; for (int t = 0; t < lead[1]; t++) st[m++] = '-'; continue; }
                st[m++] = w[i] == '*' ? cs[ci++] : w[i];
                for (int t = 0; t < gap[i]; t++) st[m++] = '-';
            }
            st[m] = 0;
            Q h[2]; h[0].h = h[0].n = h[1].h = h[1].n = 0; int side = 0;
            for (int i = 0; i < m; i++) { if (st[i] == '/') { side = 1; continue; } push(&h[side], st[i]); }
            int p = 0, t; char pile[128];
            for (t = 0; t < 20000 && h[0].n && h[1].n; t++) {
                int np = 0, battle = 0, tp = 1;
                while (tp > 0 && h[p].n) {
                    char c = pop(&h[p]); pile[np++] = c;
                    if (c == '-') { if (battle) tp--; else p ^= 1; }
                    else { battle = 1; tp = pen(c); p ^= 1; }
                }
                if (tp > 0) break;
                p ^= 1;
                for (int i = 0; i < np; i++) push(&h[p], pile[i]);
            }
            if (t == 20000) {
                printf("%s\t", st);
                for (int i = 0; i < h[0].n; i++) putchar(h[0].c[(h[0].h + i) % CAP]);
                putchar('/');
                for (int i = 0; i < h[1].n; i++) putchar(h[1].c[(h[1].h + i) % CAP]);
                printf(" %d\n", p);
            }
                /* next composition (reverse lexicographic) */
                int i = nj - 1; while (i > 0 && comp[i] == 0) i--;
                if (i == 0) break;
                int v = comp[i]; comp[i] = 0; comp[i - 1]++; comp[nj - 1] = v - 1;
            }
        }
    }
    return 0;
}

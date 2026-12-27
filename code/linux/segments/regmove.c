/* regmove N: class cycles (full pack, m0 = 2, J0-free) of size N, 1 in SAMP. Per trick: register (short hand) before,
   leader (R = register hand, T = tape hand), pile, winner (R/T), register after (the short hand after the trick; if the
   hands swap roles, marked '!'). Lines: "M Rbefore lead pile win Rafter swap". */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <omp.h>
#define MAXN 72
typedef struct { unsigned char c[2][MAXN]; int n[2], p; } S;
static int pen(int c) { return c == 'J' ? 1 : c == 'Q' ? 2 : c == 'K' ? 3 : c == 'A' ? 4 : 0; }
static int eq(const S *a, const S *b) { return a->p == b->p && a->n[0] == b->n[0] && !memcmp(a->c[0], b->c[0], a->n[0]) && !memcmp(a->c[1], b->c[1], a->n[1]); }
static int trick(S *s, int *j0, char *w) { unsigned char pile[MAXN]; int np = 0, battle = 0, to = 1, p = s->p, h0[2] = {0, 0};
    while (to > 0) { if (h0[p] >= s->n[p]) return -1; int c = s->c[p][h0[p]++]; pile[np++] = c; if (c == '-') { if (battle) to--; else p ^= 1; } else { if (battle && np >= 2 && pile[np - 2] == 'J') *j0 = 1; battle = 1; to = pen(c); p ^= 1; } }
    int win = p ^ 1; for (int r = 0; r < 2; r++) { memmove(s->c[r], s->c[r] + h0[r], s->n[r] - h0[r]); s->n[r] -= h0[r]; } memcpy(s->c[win] + s->n[win], pile, np); s->n[win] += np; s->p = win;
    if (w) { memcpy(w, pile, np); w[np] = 0; } return win; }
int main(int argc, char **argv) {
    int N = atoi(argv[1]), SAMP = getenv("SAMP") ? atoi(getenv("SAMP")) : 10; long seen = 0;
    enum { B = 200000 }; char **keys = malloc(B * sizeof(char *));
    for (int f = 2; f < argc; f++) { char cmd[600]; snprintf(cmd, 600, "zcat %s", argv[f]); FILE *z = popen(cmd, "r"); char line[512]; int eof = 0;
        while (!eof) { int nb = 0;
            while (nb < B) { if (!fgets(line, 512, z)) { eof = 1; break; } char key[300], pack[40]; int n;
                if (sscanf(line, "%299s %39s %d", key, pack, &n) < 3 || strcmp(pack, "AAAAJJJJKKKKQQQQ") || n != N) continue; if (seen++ % SAMP) continue; keys[nb++] = strdup(key); }
            #pragma omp parallel for schedule(dynamic, 16)
            for (int q = 0; q < nb; q++) { S s; memset(&s, 0, sizeof s); char *sl = strchr(keys[q], '/'); s.n[0] = sl - keys[q]; memcpy(s.c[0], keys[q], s.n[0]); s.n[1] = strlen(sl + 1); memcpy(s.c[1], sl + 1, s.n[1]);
                S st = s; int m = 99, j0 = 0, T = 0, bad = 0; char *out = malloc(1 << 20); int ol = 0;
                do { int a = s.n[0] < s.n[1] ? 0 : 1; if (s.n[a] < m) m = s.n[a]; char rb[MAXN + 1], w[MAXN + 1]; memcpy(rb, s.c[a], s.n[a]); rb[s.n[a]] = 0; int lead = s.p == a;
                    int win = trick(&s, &j0, w); if (win < 0) { bad = 1; break; } T++;
                    int a2 = s.n[0] < s.n[1] ? 0 : 1; char ra[MAXN + 1]; memcpy(ra, s.c[a2], s.n[a2]); ra[s.n[a2]] = 0;
                    if (ol < (1 << 20) - 400) ol += sprintf(out + ol, "M %s %c %s %c %s %c\n", rb, lead ? 'R' : 'T', w, win == a ? 'R' : 'T', ra, a2 != a ? '!' : '.');
                } while (!eq(&s, &st) && T < 400000);
                if (!bad && m == 2 && !j0) {
                    #pragma omp critical
                    fputs(out, stdout); }
                free(out); free(keys[q]); } }
        pclose(z); }
    return 0; }

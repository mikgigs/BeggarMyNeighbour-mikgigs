/* j0trace PACK N1 N2 files...: for bank cycles of PACK, size N1..N2, whose period has a Jack answered at once by a court (J0),
   print the full trick trace: trick no, leader, hands before (hand0 / hand1), pile word, marks: J0, and "*" where min hand reached. */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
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
static int isj0(const char *w) { for (int i = 0; w[i] && w[i + 1]; i++) if (w[i] == 'J' && w[i + 1] != '-') return 1; return 0; }
int main(int argc, char **argv) {
    const char *PACK = argv[1]; int N1 = atoi(argv[2]), N2 = atoi(argv[3]);
    for (int f = 4; f < argc; f++) { char cmd[600]; snprintf(cmd, 600, "zcat %s", argv[f]); FILE *z = popen(cmd, "r"); char line[512];
        while (fgets(line, 512, z)) { char key[300], pack[40], re[40] = "?"; int n, t;
            if (sscanf(line, "%299s %39s %d %d %39s", key, pack, &n, &t, re) < 3 || strcmp(pack, PACK) || n < N1 || n > N2) continue;
            S s; memset(&s, 0, sizeof s); char *sl = strchr(key, '/'); s.n[0] = sl - key; memcpy(s.c[0], key, s.n[0]);
            s.n[1] = strlen(sl + 1); memcpy(s.c[1], sl + 1, s.n[1]);
            S st = s; int T = 0, any = 0, m = 999; char w[MAXN];
            do { if (s.n[0] < m) m = s.n[0]; if (s.n[1] < m) m = s.n[1]; if (!trick(&s, w)) break; T++; if (isj0(w)) any = 1; } while (!eq(&s, &st) && T < 400000);
            if (!any) continue;
            printf("== %s n=%d m0=%d period=%d reach=%s\n", key, n, m, T, re); s = st; T = 0;
            do { int mm = s.n[0] < s.n[1] ? s.n[0] : s.n[1];
                char h[2][MAXN + 1]; for (int q = 0; q < 2; q++) { memcpy(h[q], s.c[q], s.n[q]); h[q][s.n[q]] = 0; }
                int L = s.p; trick(&s, w); T++;
                printf("%4d L%d %c %36s / %-36s | %-16s %s\n", T, L, mm == m ? '*' : ' ', h[0], h[1], w, isj0(w) ? "J0" : ""); } while (!eq(&s, &st)); }
        pclose(z); }
    return 0; }

/* For every bank cycle of a given pack: play one period. For each court X played, note how it is answered:
   by a court after i blanks (i = 0 .. pen(X)-1), or paid in full. Per size: number of cycles that contain
   at least one "X answered after i blanks" event, for every X and i.  Usage: answerbank PACK bank_*.txt.gz */
#include <stdio.h>
#include <string.h>
#include <stdlib.h>
#define CAP 256
static int pen(char c) { return c == 'J' ? 1 : c == 'Q' ? 2 : c == 'K' ? 3 : c == 'A' ? 4 : 0; }
static int ri(char c) { return c == 'J' ? 0 : c == 'Q' ? 1 : c == 'K' ? 2 : 3; }
typedef struct { char c[CAP]; int h, n; } Q;
static void push(Q *q, char x) { q->c[(q->h + q->n++) % CAP] = x; }
static char pop(Q *q) { char x = q->c[q->h]; q->h = (q->h + 1) % CAP; q->n--; return x; }
static void str(Q *q, char *s) { for (int i = 0; i < q->n; i++) s[i] = q->c[(q->h + i) % CAP]; s[q->n] = 0; }
int main(int argc, char **argv) {
    static long cyc[80], has[80][4][5], hy[80][4][4][4];
    const char *want = argv[1];
    for (int f = 2; f < argc; f++) {
        char cmd[600]; snprintf(cmd, sizeof cmd, "zcat %s", argv[f]); FILE *z = popen(cmd, "r"); char line[512];
        while (fgets(line, sizeof line, z)) {
            char key[200], pack[40]; int n; if (sscanf(line, "%199s %39s %d", key, pack, &n) != 3) continue;
            if (strcmp(pack, want) || n >= 80) continue;
            char *sl = strchr(key, '/'); *sl = 0; Q h[2]; h[0].h = h[0].n = h[1].h = h[1].n = 0;
            for (char *c = key; *c; c++) push(&h[0], *c); for (char *c = sl + 1; *c; c++) push(&h[1], *c);
            char a0[CAP], b0[CAP], x[CAP], y[CAP]; strcpy(a0, key); strcpy(b0, sl + 1);
            int p = 0, ok = 0, ev[4][5], ey[4][4][4]; memset(ev, 0, sizeof ev); memset(ey, 0, sizeof ey);
            for (int t = 0; t < 200000; t++) {
                char pile[CAP]; int np = 0, battle = 0, tp = 1, q = p, dead = 0, cur = -1, paid = 0;
                while (tp > 0) { if (!h[q].n) { dead = 1; break; } char c = pop(&h[q]); pile[np++] = c;
                    if (c == '-') { if (battle) { tp--; paid++; } else q ^= 1; }
                    else { if (cur >= 0) { ev[cur][paid] = 1; ey[cur][paid][ri(c)] = 1; } cur = ri(c); paid = 0; battle = 1; tp = pen(c); q ^= 1; } }
                if (dead) break;
                if (cur >= 0) ev[cur][4] = 1;   /* the last court of the trick is paid in full (slot 4 = paid) */
                q ^= 1; for (int k = 0; k < np; k++) push(&h[q], pile[k]); p = q;
                if (p == 0) { str(&h[0], x); str(&h[1], y); if (!strcmp(x, a0) && !strcmp(y, b0)) { ok = 1; break; } }
            }
            if (!ok) continue;
            cyc[n]++; for (int r = 0; r < 4; r++) for (int i = 0; i < 5; i++) has[n][r][i] += ev[r][i]; for (int r = 0; r < 4; r++) for (int i = 0; i < 4; i++) for (int y = 0; y < 4; y++) hy[n][r][i][y] += ey[r][i][y];
        }
        pclose(z);
    }
    const char *R = "JQKA";
    long tot29 = 0; for (int n = 29; n < 80; n++) tot29 += cyc[n];
    printf("pack %s: X answered by court Y after i blanks; cycles (of %ld at sizes 29+) containing it, and the sizes 29+ where it is absent\n", want, tot29);
    for (int r = 0; r < 4; r++) for (int i = 0; i < pen(R[r]); i++) for (int y = 0; y < 4; y++) {
        long s = 0; for (int n = 29; n < 80; n++) s += hy[n][r][i][y];
        printf("%c%d by %c: %ld (%.4f%%)  absent at:", R[r], i, R[y], s, 100.0 * s / tot29);
        int cnt = 0; for (int n = 29; n < 80; n++) if (cyc[n] && !hy[n][r][i][y]) { printf(" %d", n); cnt++; }
        if (!cnt) printf(" none"); printf("\n"); }
    printf("pack %s: cycles with at least one event 'X answered by a court after i blanks' (X0 = at once)\n", want);
    for (int n = 0; n < 80; n++) if (cyc[n]) {
        printf("n=%d cycles %ld |", n, cyc[n]);
        for (int r = 0; r < 4; r++) { printf(" "); for (int i = 0; i < pen(R[r]); i++) printf(" %c%d:%ld", R[r], i, has[n][r][i]); printf(" |"); }
        printf("\n"); }
    return 0;
}

/* For every full-pack bank cycle: play one period, find the census-canonical position (smallest min hand, then
   smallest "leader/other" string), and record the tail court of the leader and of the follower there.
   Per size: cycles, follower-tail counts J/Q/K/A, leader-tail counts, leader-bigger violations. */
#include <stdio.h>
#include <string.h>
#include <stdlib.h>
#define CAP 256
static int pen(char c) { return c == 'J' ? 1 : c == 'Q' ? 2 : c == 'K' ? 3 : c == 'A' ? 4 : 0; }
typedef struct { char c[CAP]; int h, n; } Q;
static void push(Q *q, char x) { q->c[(q->h + q->n++) % CAP] = x; }
static char pop(Q *q) { char x = q->c[q->h]; q->h = (q->h + 1) % CAP; q->n--; return x; }
static void str(Q *q, char *s) { for (int i = 0; i < q->n; i++) s[i] = q->c[(q->h + i) % CAP]; s[q->n] = 0; }
static int ri(char c) { return c == 'J' ? 0 : c == 'Q' ? 1 : c == 'K' ? 2 : c == 'A' ? 3 : 4; }
static char tailc(const char *s) { /* court that ends the hand: last non-blank */
    int L = strlen(s); for (int i = L - 1; i >= 0; i--) if (s[i] != '-') return s[i]; return '?'; }
int main(int argc, char **argv) {
    static long cyc[80], fol[80][5], lead[80][5], notbig[80], pairs[80][5][5], mh[80][16], ex[80], lb2[80][40], pf[80][64], gp[8][40], jg[40][40];
    for (int f = 1; f < argc; f++) {
        char cmd[600]; snprintf(cmd, sizeof cmd, "zcat %s", argv[f]); FILE *z = popen(cmd, "r"); char line[512];
        while (fgets(line, sizeof line, z)) {
            char key[200], pack[40]; int n; if (sscanf(line, "%199s %39s %d", key, pack, &n) != 3) continue;
            if (strcmp(pack, "AAAAJJJJKKKKQQQQ") || n >= 80) continue;
            char *sl = strchr(key, '/'); *sl = 0; Q h[2]; h[0].h = h[0].n = h[1].h = h[1].n = 0;
            for (char *c = key; *c; c++) push(&h[0], *c); for (char *c = sl + 1; *c; c++) push(&h[1], *c);
            char a0[CAP], b0[CAP]; strcpy(a0, key); strcpy(b0, sl + 1);
            int p = 0, ok = 0, bm = 1 << 30; char best[2 * CAP + 2] = "", bl[CAP], bo[CAP];
            for (int t = 0; t < 200000; t++) {
                /* evaluate the position at this trick boundary: p to move */
                char x[CAP], y[CAP], s[2 * CAP + 2]; str(&h[p], x); str(&h[p ^ 1], y);
                int m = h[0].n < h[1].n ? h[0].n : h[1].n;
                snprintf(s, sizeof s, "%s/%s", x, y);
                if (m < bm || (m == bm && strcmp(s, best) < 0)) { bm = m; strcpy(best, s); strcpy(bl, x); strcpy(bo, y); }
                char pile[CAP]; int np = 0, battle = 0, tp = 1, q = p, dead = 0;
                while (tp > 0) { if (!h[q].n) { dead = 1; break; } char c = pop(&h[q]); pile[np++] = c;
                    if (c == '-') { if (battle) tp--; else q ^= 1; } else { battle = 1; tp = pen(c); q ^= 1; } }
                if (dead) break;
                q ^= 1; for (int k = 0; k < np; k++) push(&h[q], pile[k]); p = q;
                if (p == 0) { str(&h[0], x); str(&h[1], y); if (!strcmp(x, a0) && !strcmp(y, b0)) { ok = 1; break; } }
            }
            if (!ok) continue;
            cyc[n]++; int li = ri(tailc(bl)), fi = ri(tailc(bo));
            lead[n][li]++; fol[n][fi]++; pairs[n][li][fi]++;
            if ((int)strlen(bl) <= (int)strlen(bo)) notbig[n]++;
            mh[n][bm < 15 ? bm : 15]++;
            if (bm == 2 && n >= 29) { int i = 0, g = 0, z = 0; int g1 = -1, g2 = -1; while (bl[i]) { if (bl[i] == '-') g++; else { if (g1 < 0) g1 = g; else { g2 = g; break; } g = 0; } i++; } if (g1 >= 0 && g2 >= 0) jg[g1 < 39 ? g1 : 39][g2 < 39 ? g2 : 39]++; (void)z; }
            if (bm == 2 && n >= 29) { int i = 0, g = 0, ci = 0; while (bl[i] && ci < 8) { if (bl[i] == '-') g++; else { gp[ci][g < 39 ? g : 39]++; ci++; g = 0; } i++; } }
            if (bm == 2) { int z = 0; while (bl[z] == '-') z++; lb2[n][z < 39 ? z : 39]++;
                int code = 0; for (int i = 0; i < 6; i++) code = code * 2 + (bl[i] != '-'); pf[n][code]++; }
            if (bm > 2 && ex[n] < 3) { ex[n]++; fprintf(stderr, "n=%d m0=%d %s\n", n, bm, best); }
        }
        pclose(z);
    }
    for (int a = 0; a < 40; a++) { long t = 0; for (int b = 0; b < 40; b++) t += jg[a][b]; if (!t) continue; printf("first gap %d -> second gap:", a); for (int b = 0; b < 40; b++) if (jg[a][b]) printf(" %d:%ld", b, jg[a][b]); printf("\n"); }
    for (int c = 0; c < 8; c++) { printf("gap before court %d (sizes 29+):", c + 1); for (int g = 0; g < 40; g++) if (gp[c][g]) printf(" %d:%ld", g, gp[c][g]); printf("\n"); }
    for (int n = 0; n < 80; n++) if (cyc[n]) { printf("n=%d m0=2 leading blanks of the long hand:", n); for (int k = 0; k < 40; k++) if (lb2[n][k]) printf(" %d:%ld", k, lb2[n][k]); printf("\n"); }
    for (int n = 0; n < 80; n++) if (cyc[n]) { printf("n=%d first 6 cards (x = court):", n); for (int c = 0; c < 64; c++) if (pf[n][c]) { printf(" "); for (int i = 5; i >= 0; i--) printf("%c", (c >> i) & 1 ? 'x' : '-'); printf(":%ld", pf[n][c]); } printf("\n"); }
    for (int n = 0; n < 80; n++) if (cyc[n]) {
        printf("n=%d m0 histogram:", n); for (int k = 0; k < 16; k++) if (mh[n][k]) printf(" %d:%ld", k, mh[n][k]); printf("\n"); }
    for (int n = 0; n < 80; n++) if (cyc[n])
        printf("n=%d cycles %ld | follower tail J %ld Q %ld K %ld A %ld | leader tail J %ld Q %ld K %ld A %ld | leader not bigger %ld\n",
               n, cyc[n], fol[n][0], fol[n][1], fol[n][2], fol[n][3], lead[n][0], lead[n][1], lead[n][2], lead[n][3], notbig[n]);
    return 0;
}

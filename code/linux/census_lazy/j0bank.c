/* For every full-pack bank cycle: play one period; count Jacks answered at once by a court (J0), split into
   Jacks that START a battle and Jacks played while PAYING. Per size: cycles, cycles with J0 (any / start / paying). */
#include <stdio.h>
#include <string.h>
#include <stdlib.h>
#define CAP 256
static int pen(char c) { return c == 'J' ? 1 : c == 'Q' ? 2 : c == 'K' ? 3 : c == 'A' ? 4 : 0; }
typedef struct { char c[CAP]; int h, n; } Q;
static void push(Q *q, char x) { q->c[(q->h + q->n++) % CAP] = x; }
static char pop(Q *q) { char x = q->c[q->h]; q->h = (q->h + 1) % CAP; q->n--; return x; }
static void str(Q *q, char *s) { for (int i = 0; i < q->n; i++) s[i] = q->c[(q->h + i) % CAP]; s[q->n] = 0; }
int main(int argc, char **argv) {
    long cyc[80] = {0}, any[80] = {0}, st[80] = {0}, pay[80] = {0};
    for (int f = 1; f < argc; f++) {
        char cmd[600]; snprintf(cmd, sizeof cmd, "zcat %s", argv[f]); FILE *z = popen(cmd, "r"); char line[512];
        while (fgets(line, sizeof line, z)) {
            char key[200], pack[40]; int n; if (sscanf(line, "%199s %39s %d", key, pack, &n) != 3) continue;
            if (strcmp(pack, "AAAAJJJJKKKKQQQQ") || n >= 80) continue;
            char *sl = strchr(key, '/'); *sl = 0; Q h[2]; h[0].h = h[0].n = h[1].h = h[1].n = 0;
            for (char *c = key; *c; c++) push(&h[0], *c); for (char *c = sl + 1; *c; c++) push(&h[1], *c);
            char a0[CAP], b0[CAP], x[CAP], y[CAP]; strcpy(a0, key); strcpy(b0, sl + 1);
            int p = 0, fs = 0, fp = 0, ok = 0;
            for (int t = 0; t < 200000; t++) {
                char pile[CAP]; int np = 0, battle = 0, tp = 1, q = p, prevJ = 0, prevJpay = 0, dead = 0;
                while (tp > 0) { if (!h[q].n) { dead = 1; break; } char c = pop(&h[q]); pile[np++] = c;
                    if (prevJ && c != '-') { if (prevJpay) fp = 1; else fs = 1; }
                    prevJ = 0;
                    if (c == '-') { if (battle) tp--; else q ^= 1; }
                    else { if (c == 'J') { prevJ = 1; prevJpay = battle; } battle = 1; tp = pen(c); q ^= 1; } }
                if (dead) break;
                q ^= 1; for (int k = 0; k < np; k++) push(&h[q], pile[k]); p = q;
                if (p == 0) { str(&h[0], x); str(&h[1], y); if (!strcmp(x, a0) && !strcmp(y, b0)) { ok = 1; break; } }
            }
            if (!ok) continue;
            cyc[n]++; if (fs || fp) any[n]++; if (fs) st[n]++; if (fp) pay[n]++;
        }
        pclose(z);
    }
    for (int n = 0; n < 80; n++) if (cyc[n]) printf("n=%d cycles %ld  J0 any %ld  (Jack starting a battle %ld, Jack played while paying %ld)\n", n, cyc[n], any[n], st[n], pay[n]);
    return 0;
}

/* classify: stdin lines "... POSITION" (last field; free courts in lower case, played as A). Play the position to its
   cycle, find the working courts (end a trick in one period), and print "PATTERN<TAB>SKELETON<TAB>POSITION" where the
   skeleton is the least position string over the period (free = '*', as fill_new.skel_of) and the pattern is the
   skeleton without blanks. Usage: classify < hits */
#include <stdio.h>
#include <string.h>
#include <ctype.h>
#define CAP 160
static inline int pen(char c) { return c == 'J' ? 1 : c == 'Q' ? 2 : c == 'K' ? 3 : c == 'A' ? 4 : 0; }
typedef struct { unsigned char c[CAP]; int h, n; } Q;
static char rk[CAP];
static void push(Q *q, unsigned char x) { q->c[(q->h + q->n++) % CAP] = x; }
static unsigned char pop(Q *q) { unsigned char x = q->c[q->h]; q->h = (q->h + 1) % CAP; q->n--; return x; }
static int trick(Q h[2], int *p, int *win) {
    unsigned char pile[CAP]; int n = 0, battle = 0, tp = 1, q = *p, last = -1;
    while (tp > 0) { if (!h[q].n) return 1; unsigned char c = pop(&h[q]); pile[n++] = c;
        if (rk[c] == '-') { if (battle) tp--; else q ^= 1; } else { battle = 1; tp = pen(rk[c]); last = c; q ^= 1; } }
    q ^= 1; for (int k = 0; k < n; k++) push(&h[q], pile[k]); *p = q; *win = last; return 0;
}
static void str(Q h[2], int p, char *s) {   /* rank string, leader first */
    int k = 0; for (int s2 = 0; s2 < 2; s2++) { Q *q = &h[s2 ? p ^ 1 : p];
        for (int i = 0; i < q->n; i++) s[k++] = rk[q->c[(q->h + i) % CAP]]; if (!s2) s[k++] = '/'; } s[k] = 0;
}
int main(void) {
    char line[1024];
    while (fgets(line, sizeof line, stdin)) {
        line[strcspn(line, "\r\n")] = 0; char *pos = strrchr(line, ' '); pos = pos ? pos + 1 : line;
        char *sl = strchr(pos, '/'); if (!sl) continue;
        int la = sl - pos, lb = strlen(sl + 1); Q h[2]; h[0].h = h[0].n = h[1].h = h[1].n = 0;
        for (int i = 0; i < la + lb; i++) { char c = i < la ? pos[i] : sl[1 + i - la];
            if (islower((unsigned char)c) || isdigit((unsigned char)c)) c = 'A'; rk[i] = c; push(&h[i < la ? 0 : 1], i); }
        char s0[CAP], s[CAP]; str(h, 0, s0);
        /* rank-level period (identical ranks interchangeable) */
        int p = 0, T = 0, won[CAP] = {0}, ok = 0;
        while (T < 200000) { int w; if (trick(h, &p, &w)) break; T++; if (w >= 0) won[w] = 1; str(h, p, s); if (p == 0 && !strcmp(s, s0)) { ok = 1; break; } }
        if (!ok) { printf("NOCYCLE\t-\t%s\n", pos); continue; }
        /* identity-level: run more periods so every court that can win is seen (free court orbit) */
        for (int r = 0; r < 60 * T && r < 400000; r++) { int w; trick(h, &p, &w); if (w >= 0) won[w] = 1; }
        /* back to the start position by rank, then scan one period for the least skeleton */
        h[0].h = h[0].n = h[1].h = h[1].n = 0; for (int i = 0; i < la + lb; i++) push(&h[i < la ? 0 : 1], i); p = 0;
        char best[CAP] = "";
        for (int t = 0; t < T; t++) {
            char sk[CAP]; int k = 0;
            for (int s2 = 0; s2 < 2; s2++) { Q *q = &h[s2 ? p ^ 1 : p];
                for (int i = 0; i < q->n; i++) { unsigned char c = q->c[(q->h + i) % CAP]; sk[k++] = rk[c] == '-' ? '-' : won[c] ? rk[c] : '*'; }
                if (!s2) sk[k++] = '/'; }
            sk[k] = 0; if (!best[0] || strcmp(sk, best) < 0) strcpy(best, sk);
            int w; trick(h, &p, &w);
        }
        char pat[CAP]; int k = 0; for (char *c = best; *c; c++) if (*c != '-') pat[k++] = *c; pat[k] = 0;
        printf("%s\t%s\t%s\n", pat, best, pos);
    }
    return 0;
}

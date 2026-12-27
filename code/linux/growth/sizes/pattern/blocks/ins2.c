/* Grow cycles by two blanks: stdin lines "A/B" (a cycle position, A leads). For every pair of insertion points
   i <= j in the 50-card position (insertion point = before card k of A, end of A, before card k of B, end of B), insert a
   blank at each and play the new position up to 20000 tricks; still running = it fell into a cycle: print
   "A'/B'<TAB>end-position p". stderr: positions, games, loops. Usage: ins2 < states */
#include <stdio.h>
#include <string.h>
#define CAP 128
typedef struct { char c[CAP]; int h, n; } Q;
static inline void push(Q *q, char x) { q->c[(q->h + q->n++) % CAP] = x; }
static inline char pop(Q *q) { char x = q->c[q->h]; q->h = (q->h + 1) % CAP; q->n--; return x; }
static inline int pen(char c) { return c == 'J' ? 1 : c == 'Q' ? 2 : c == 'K' ? 3 : c == 'A' ? 4 : 0; }
int main(void) {
    char line[256]; long pos = 0, games = 0, loops = 0;
    while (fgets(line, sizeof line, stdin)) {
        line[strcspn(line, "\r\n \t")] = 0; char *sl = strchr(line, '/'); if (!sl) continue; pos++;
        int la = sl - line, lb = strlen(sl + 1), L = la + lb, P = L + 2;   /* insertion points 0..L+1 */
        char all[128]; memcpy(all, line, la); memcpy(all + la, sl + 1, lb);
        for (int i = 0; i < P; i++) for (int j = i; j < P; j++) {
            /* point k < la+1 is in A (before card k, k == la = end of A); else in B (k-la-1) */
            char A[80], B[80]; int na = 0, nb = 0;
            for (int k = 0; k <= la; k++) {
                if (k == i) A[na++] = '-';
                if (k == j) A[na++] = '-';
                if (k < la) A[na++] = all[k];
            }
            for (int k = 0; k <= lb; k++) {
                int q = la + 1 + k;
                if (q == i) B[nb++] = '-';
                if (q == j) B[nb++] = '-';
                if (k < lb) B[nb++] = all[la + k];
            }
            games++;
            Q h[2]; h[0].h = h[0].n = h[1].h = h[1].n = 0;
            for (int k = 0; k < na; k++) push(&h[0], A[k]);
            for (int k = 0; k < nb; k++) push(&h[1], B[k]);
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
                for (int k = 0; k < np; k++) push(&h[p], pile[k]);
            }
            if (t == 20000) {
                loops++;
                fwrite(A, 1, na, stdout); putchar('/'); fwrite(B, 1, nb, stdout); putchar('\t');
                for (int k = 0; k < h[0].n; k++) putchar(h[0].c[(h[0].h + k) % CAP]);
                putchar('/');
                for (int k = 0; k < h[1].n; k++) putchar(h[1].c[(h[1].h + k) % CAP]);
                printf(" %d\n", p);
            }
        }
    }
    fprintf(stderr, "positions %ld games %ld loops %ld\n", pos, games, loops);
    return 0;
}

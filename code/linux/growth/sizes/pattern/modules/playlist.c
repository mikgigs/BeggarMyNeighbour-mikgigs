/* Read lines "B" from stdin: bigger hand B, smaller hand "J-", bigger hand (player 0) leads. Play up to 20000 tricks.
   Print "B<TAB>a/b p" for every game still running (state after 20000 tricks). */
#include <stdio.h>
#include <string.h>
#define CAP 128
typedef struct { char c[CAP]; int h, n; } Q;
static void push(Q *q, char x) { q->c[(q->h + q->n++) % CAP] = x; }
static char pop(Q *q) { char x = q->c[q->h]; q->h = (q->h + 1) % CAP; q->n--; return x; }
static int pen(char c) { return c == 'J' ? 1 : c == 'Q' ? 2 : c == 'K' ? 3 : c == 'A' ? 4 : 0; }
int main(void) {
    char line[256]; long games = 0, inf = 0;
    while (fgets(line, sizeof line, stdin)) {
        int L = strcspn(line, "\r\n"); line[L] = 0; if (!L) continue; games++;
        Q h[2]; h[0].h = h[0].n = h[1].h = h[1].n = 0;
        for (int i = 0; i < L; i++) push(&h[0], line[i]);
        push(&h[1], 'J'); push(&h[1], '-');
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
            inf++; printf("%s\t", line);
            for (int i = 0; i < h[0].n; i++) putchar(h[0].c[(h[0].h + i) % CAP]);
            putchar('/');
            for (int i = 0; i < h[1].n; i++) putchar(h[1].c[(h[1].h + i) % CAP]);
            printf(" %d\n", p);
        }
    }
    fprintf(stderr, "games %ld infinite %ld\n", games, inf);
    return 0;
}

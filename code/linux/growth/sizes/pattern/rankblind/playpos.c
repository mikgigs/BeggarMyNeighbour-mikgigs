/* Read lines "a/b p"; play up to 20000 tricks; print "a/b p<TAB>end-state" for games still running. */
#include <stdio.h>
#include <string.h>
#define CAP 128
typedef struct { char c[CAP]; int h, n; } Q;
static void push(Q *q, char x) { q->c[(q->h + q->n++) % CAP] = x; }
static char pop(Q *q) { char x = q->c[q->h]; q->h = (q->h + 1) % CAP; q->n--; return x; }
static int pen(char c) { return c == 'J' ? 1 : c == 'Q' ? 2 : c == 'K' ? 3 : c == 'A' ? 4 : 0; }
int main(void) {
    char line[256];
    while (fgets(line, sizeof line, stdin)) {
        line[strcspn(line, "\r\n")] = 0; char *sl = strchr(line, '/'), *sp = strchr(line, ' ');
        if (!sl || !sp) continue;
        Q h[2]; h[0].h = h[0].n = h[1].h = h[1].n = 0;
        for (char *c = line; c < sl; c++) push(&h[0], *c);
        for (char *c = sl + 1; c < sp; c++) push(&h[1], *c);
        int p = sp[1] - '0', t; char pile[128];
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
            printf("%s\t", line);
            for (int i = 0; i < h[0].n; i++) putchar(h[0].c[(h[0].h + i) % CAP]);
            putchar('/');
            for (int i = 0; i < h[1].n; i++) putchar(h[1].c[(h[1].h + i) % CAP]);
            printf(" %d\n", p);
        }
    }
    return 0;
}

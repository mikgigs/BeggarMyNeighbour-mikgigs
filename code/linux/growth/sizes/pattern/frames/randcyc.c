/* Unbiased cycles: random deals of n cards (4A 4K 4Q 4J + blanks), played until 20000 tricks; a game still running
   is infinite (checked later in Python). Prints the state after 20000 tricks: "a/b p".
   Usage: randcyc N GAMES SEED */
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
static uint64_t s;
static uint64_t rnd(void) { s ^= s << 13; s ^= s >> 7; s ^= s << 17; return s; }
#define CAP 128
typedef struct { char c[CAP]; int h, n; } Q;
static void push(Q *q, char x) { q->c[(q->h + q->n++) % CAP] = x; }
static char pop(Q *q) { char x = q->c[q->h]; q->h = (q->h + 1) % CAP; q->n--; return x; }
static int pen(char c) { return c == 'J' ? 1 : c == 'Q' ? 2 : c == 'K' ? 3 : c == 'A' ? 4 : 0; }
int main(int argc, char **argv) {
    int N = atoi(argv[1]); long G = atol(argv[2]); s = 88172645463325252ULL ^ (uint64_t)atol(argv[3]) * 2654435761ULL;
    char deck[64]; long found = 0;
    for (long g = 0; g < G; g++) {
        int k = 0; const char *ct = "AAAAKKKKQQQQJJJJ";
        for (; k < 16; k++) deck[k] = ct[k];
        for (; k < N; k++) deck[k] = '-';
        for (int i = N - 1; i > 0; i--) { int j = rnd() % (i + 1); char t = deck[i]; deck[i] = deck[j]; deck[j] = t; }
        Q h[2]; h[0].h = h[0].n = h[1].h = h[1].n = 0;
        int cut = 1 + rnd() % (N - 1); for (int i = 0; i < cut; i++) push(&h[0], deck[i]);
        for (int i = cut; i < N; i++) push(&h[1], deck[i]);
        int p = 0, t;
        char pile[64];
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
            found++;
            for (int i = 0; i < h[0].n; i++) putchar(h[0].c[(h[0].h + i) % CAP]);
            putchar('/');
            for (int i = 0; i < h[1].n; i++) putchar(h[1].c[(h[1].h + i) % CAP]);
            printf(" %d\n", p);
        }
    }
    fprintf(stderr, "n=%d games=%ld infinite=%ld\n", N, G, found);
    return 0;
}

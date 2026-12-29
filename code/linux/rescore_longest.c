/* Rescore 'turns tricks deck' lines with the rule of playbmn_gpu.cu play(): a trick starts only if both hands have
   cards; a player who must play and has no card ends the trick, the pile goes to the other player. Prints the new line. */
#include <stdio.h>
#include <string.h>
static int pen(char c) { return c == 'J' ? 1 : c == 'Q' ? 2 : c == 'K' ? 3 : c == 'A' ? 4 : 0; }
int main(void) {
    char ln[256], d[64]; unsigned t0, k0;
    static char H[2][1 << 16]; static char pile[64];
    while (fgets(ln, sizeof ln, stdin)) {
        if (sscanf(ln, "%u %u %63s", &t0, &k0, d) != 3) continue;
        int h[2] = {0, 0}, n[2] = {26, 26}; const int M = 1 << 16;
        for (int i = 0; i < 26; i++) { H[0][i] = d[i]; H[1][i] = d[26 + i]; }
        int p = 0; unsigned turns = 0, tricks = 0;
        while (n[0] && n[1] && turns < 10000000) {
            int np = 0, pe = 0;
            for (;;) {
                if (!n[p]) break;
                char c = H[p][h[p]]; h[p] = (h[p] + 1) & (M - 1); n[p]--; pile[np++] = c; turns++;
                if (pen(c)) { pe = pen(c); p ^= 1; continue; }
                if (!pe) { p ^= 1; continue; }
                if (--pe == 0) break;
            }
            p ^= 1; for (int i = 0; i < np; i++) { H[p][(h[p] + n[p]) & (M - 1)] = pile[i]; n[p]++; } tricks++;
        }
        printf("%u %u %s\n", turns, tricks, d);
    }
    return 0;
}

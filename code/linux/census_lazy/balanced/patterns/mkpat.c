/* mkpat WIDTH < starts > file : the blank / court windows of start words (one "P/Q" a line; last column of cutaudit), for PATTERNS of lcbal.
   Lines: places before the word, place of "/" (WIDTH = none), 1 = ends with the word, the windows as bits (1 = court, first place lowest).
   Build: gcc -O3 -o mkpat mkpat.c */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
int main(int a, char **v) { int w = atoi(v[1]); printf("W %d\n", w); static unsigned char S[24][25][2][1 << 14]; char s[300]; long n = 0; while (scanf("%299s", s) == 1) { int L = strlen(s); for (int i = 0; i <= L; i++) { int lp = i + 1 < w ? w - 1 - i : 0, sl = w, ep = i == L, b = 0; for (int j = lp; j < w; j++) { int q = i - w + 1 + j; if (q >= L) continue; if (s[q] == '/') sl = j; else if (s[q] != '-') b |= 1 << j; } S[lp][sl][ep][b] = 1; } }
  for (int x = 0; x < w; x++) for (int y = 0; y <= w; y++) for (int z = 0; z < 2; z++) for (int b = 0; b < 1 << w; b++) if (S[x][y][z][b]) { printf("%d %d %d %d\n", x, y, z, b); n++; } fprintf(stderr, "w %d: %ld windows\n", w, n); }

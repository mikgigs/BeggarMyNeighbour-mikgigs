/* lapcut: stdin cycle keys (J- kind). Find a boundary where the non-mover hand is exactly "J-" (register) and the mover's
   hand (tape) ends "J-". From there run laps (until the register is "J-" again with the tape to lead); each lap's piece
   = the original tape cards it read. Output: key | pieces | rest ; then per piece "V" if valid (a lap from piece + "-"
   with register J- reads exactly the piece) else "X", and its Jack count. */
#include <stdio.h>
#include <string.h>
#include <stdlib.h>
static int pen(int c) { return c == 'J' ? 1 : c == 'Q' ? 2 : c == 'K' ? 3 : c == 'A' ? 4 : 0; }
typedef struct { int c[2][256]; int h[2], n[2]; } G;   /* card codes: char | (id << 8), id 1.. for original tape cards */
static int MX = 0;
static int pop(G *g, int p) { int x = g->c[p][g->h[p]]; if (p == 0 && (x >> 8) > MX) MX = x >> 8; g->h[p] = (g->h[p] + 1) & 255; g->n[p]--; return x; }
static void push(G *g, int p, int x) { g->c[p][(g->h[p] + g->n[p]) & 255] = x; g->n[p]++; }
static int isreg(const G *g, int p) { return g->n[p] == 2 && (g->c[p][g->h[p]] & 255) == 'J' && (g->c[p][(g->h[p] + 1) & 255] & 255) == '-'; }
/* one trick from leader p; returns winner or -1 if game over */
static int trick(G *g, int p) { int pile[256], np = 0, need = 0, last = -1, q = p;
  for (;;) { if (g->n[q] == 0) return -1; int x = pop(g, q); pile[np++] = x; int v = pen(x & 255);
    if (v) { need = v; last = q; q ^= 1; continue; }
    if (need) { if (--need == 0) { for (int i = 0; i < np; i++) push(g, last, pile[i]); return last; } } else q ^= 1; } }
/* lap: tape player 0 leads, register player 1 = J-. Plays tricks until player 1 is J- again and player 0 leads.
   returns the max original id read by player 0 (ids are 1..L in order), or -1 on game over / guard */
static int lap(G *g, int *maxid) { int p = 0, guard = 0, mx = 0;
  MX = 0;
  do { int w = trick(g, p); if (w < 0) return -1;
    p = w; if (++guard > 100000) return -1; } while (!(p == 0 && isreg(g, 1)));
  *maxid = MX; (void)mx; return 0; }
static int valid(const char *s, int L) { G g; memset(&g, 0, sizeof g); for (int i = 0; i < L; i++) push(&g, 0, s[i] | ((i + 1) << 8)); push(&g, 0, '-' | ((L + 1) << 8));
  push(&g, 1, 'J'); push(&g, 1, '-'); int mx; if (lap(&g, &mx) < 0) return 0; return mx == L; }
int main(void) { char line[512];
  while (fgets(line, sizeof line, stdin)) { char k[300]; if (sscanf(line, "%299s", k) != 1) continue; char *sl = strchr(k, '/');
    G g; memset(&g, 0, sizeof g); for (char *c = k; c < sl; c++) push(&g, 0, *c); for (char *c = sl + 1; *c; c++) push(&g, 1, *c);
    int p = 0, found = 0;
    for (int t = 0; t < 20000 && !found; t++) { int o = p ^ 1;
      if (isreg(&g, o) && g.n[p] >= 3 && (g.c[p][(g.h[p] + g.n[p] - 1) & 255] & 255) == '-' && (g.c[p][(g.h[p] + g.n[p] - 2) & 255] & 255) == 'J') { found = 1; break; }
      p = trick(&g, p); if (p < 0) break; }
    if (!found) { printf("%s NOBOUNDARY\n", k); continue; }
    /* normalise: tape = player 0 */
    G h; memset(&h, 0, sizeof h); char tape[256]; int L = g.n[p]; for (int i = 0; i < L; i++) { tape[i] = g.c[p][(g.h[p] + i) & 255] & 255; push(&h, 0, tape[i] | ((i + 1) << 8)); }
    tape[L] = 0; push(&h, 1, 'J'); push(&h, 1, '-');
    printf("%s |", k); int used = 0, ok = 1; char out[2048]; int ol = 0;
    while (used < L - 1) { int mx; if (lap(&h, &mx) < 0) { ok = 0; break; } if (mx <= used) { ok = 0; break; }
      int len = mx - used; char seg[256]; memcpy(seg, tape + used, len); seg[len] = 0; int nj = 0; for (int i = 0; i < len; i++) nj += seg[i] == 'J';
      printf(" %s", seg); ol += sprintf(out + ol, " %c%d", valid(seg, len) ? 'V' : 'X', nj); used = mx; }
    printf(" | %s |%s%s\n", tape + used, out, ok ? "" : " FAIL"); }
  return 0; }

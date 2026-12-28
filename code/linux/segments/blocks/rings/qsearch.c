/* wtstrict: stdin "W T block" (register W, tail T after the blocks); from wstrict.c.
   wstrict: stdin "W block" -> "W period block" for blocks that are strictly periodic under the block map with register W
   (any short-hand word in place of J-; every lap of every image reads only its own block, in order). From perstrict.c. */
/* bsearch_lazy_j1: bsearch_lazy.c (rank-blind Q/K/A) with the one-Jack rule of bsearch_j1.c: the tape search stops after
   its first Jack, candidates need exactly one Jack. Usage: bsearch_lazy_j1 LMAX BMAX. Output: "period block". */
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
static int BAD = 0; /* strict: the tape must read its own cards in order (not the trailing blank, not won cards) */
static int pop(G *g, int p) { int x = g->c[p][g->h[p]]; if (p == 0) { if ((x >> 8) == MX + 1) MX++; else BAD = 1; } g->h[p] = (g->h[p] + 1) & 255; g->n[p]--; return x; }
static void push(G *g, int p, int x) { g->c[p][(g->h[p] + g->n[p]) & 255] = x; g->n[p]++; }
static char RW[64]; static int RL = 2; static char TW[64] = "-"; static int TL = 1;
static int isreg(const G *g, int p) { if (g->n[p] != RL) return 0; for (int i = 0; i < RL; i++) if ((g->c[p][(g->h[p] + i) & 255] & 255) != RW[i]) return 0; return 1; }
/* one trick from leader p; returns winner or -1 if game over */
static int trick(G *g, int p) { int pile[256], np = 0, need = 0, last = -1, q = p;
  for (;;) { if (g->n[q] == 0) return -1; int x = pop(g, q); pile[np++] = x; int v = pen(x & 255);
    if (v) { need = v; last = q; q ^= 1; continue; }
    if (need) { if (--need == 0) { for (int i = 0; i < np; i++) push(g, last, pile[i]); return last; } } else q ^= 1; } }
/* lap: tape player 0 leads, register player 1 = J-. Plays tricks until player 1 is J- again and player 0 leads.
   returns the max original id read by player 0 (ids are 1..L in order), or -1 on game over / guard */
static int lap(G *g, int *maxid) { int p = 0, guard = 0, mx = 0;
  do { int w = trick(g, p); if (w < 0) return -1;
    p = w; if (++guard > 100000) return -1; } while (!(p == 0 && isreg(g, 1)));
  *maxid = MX; (void)mx; return 0; }
static int valid(const char *s, int L) { MX = 0; G g; memset(&g, 0, sizeof g); for (int i = 0; i < L; i++) push(&g, 0, s[i] | ((i + 1) << 8)); push(&g, 0, '-' | ((L + 1) << 8));
  push(&g, 1, 'J'); push(&g, 1, '-'); int mx; if (lap(&g, &mx) < 0) return 0; return mx == L; }

/* block map: tape B + "-", register J-. Run laps until exactly |B| original cards are read (fail if a lap overshoots).
   Then the tape is B' + "-": write B' (without the final "-"). returns len(B') or -1. */
static int bmap(const char *B, int L, char *out) { MX = 0; BAD = 0; G g; memset(&g, 0, sizeof g); for (int i = 0; i < L; i++) push(&g, 0, B[i] | ((i + 1) << 8));
  for (int i = 0; i < TL; i++) push(&g, 0, TW[i]); for (int i = 0; i < RL; i++) push(&g, 1, RW[i]); int mx;
  for (int laps = 0; laps < 64; laps++) { if (lap(&g, &mx) < 0) return -1; if (BAD || MX > L) return -1; if (MX == L) {
      int n = g.n[0]; if (n < TL) return -1; for (int i = 0; i < TL; i++) if ((g.c[0][(g.h[0] + n - TL + i) & 255] & 255) != TW[i]) return -1; for (int i = 0; i < n - TL; i++) out[i] = g.c[0][(g.h[0] + i) & 255] & 255; out[n - TL] = 0; return n - TL; }
    /* lap() resets MX each call: keep cumulative */ }
  return -1; }
static int periodic(const char *B, int L, int *per) { char cur[256], nx[256]; memcpy(cur, B, L); cur[L] = 0; int l = L;
  for (int it = 1; it <= 400; it++) { int m = bmap(cur, l, nx); if (m < 0) return 0; memcpy(cur, nx, m + 1); l = m; if (l == L && !memcmp(cur, B, L)) { *per = it; return 1; } }
  return 0; }

/* ---- block search with lazy ranks ---- cards are ids: 0..63 tape positions, 64 = register J, 65 = register blank */
/* qsearch BMAX CMAX: every block of blanks and K/A courts followed by one Q (<= BMAX blanks, <= CMAX K/A, K <= 4, A <= 4),
   strictly periodic under register Q-- with tail --. Output "period block". */
static long NB = 0, NOK = 0; static int BMAX, CMAX; static char buf[128];
static void rec(int len, int b, int k, int a) {
    buf[len] = 'Q'; buf[len + 1] = 0; int per; NB++;
    if (periodic(buf, len + 1, &per)) { NOK++; printf("%d %s\n", per, buf); }
    if (b < BMAX) { buf[len] = '-'; rec(len + 1, b + 1, k, a); }
    if (k + a < CMAX && k < 4) { buf[len] = 'K'; rec(len + 1, b, k + 1, a); }
    if (k + a < CMAX && a < 4) { buf[len] = 'A'; rec(len + 1, b, k, a + 1); }
}
int main(int argc, char **argv) { BMAX = atoi(argv[1]); CMAX = atoi(argv[2]); strcpy(RW, "Q--"); RL = 3; strcpy(TW, "--"); TL = 2;
    rec(0, 0, 0, 0); fprintf(stderr, "%ld blocks tested, %ld strictly periodic\n", NB, NOK); return 0; }

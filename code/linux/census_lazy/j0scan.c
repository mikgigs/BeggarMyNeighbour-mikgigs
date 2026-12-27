/* stdin: cycle keys. Play one period card by card (own simulator, same rules); count J0 events (a Jack answered at once
   by a court) and print "key n period_tricks nJ0 events" with each event as trick#:J>C (who: m = player to move at the
   start of the period). */
#include <stdio.h>
#include <string.h>
#include <stdlib.h>
typedef struct { char c[2][128]; int h[2], n[2]; } G;   /* circular hands */
static int pen(char c) { return c == 'J' ? 1 : c == 'Q' ? 2 : c == 'K' ? 3 : c == 'A' ? 4 : 0; }
static char pop(G *g, int p) { char x = g->c[p][g->h[p]]; g->h[p] = (g->h[p] + 1) % 128; g->n[p]--; return x; }
static void push(G *g, int p, char x) { g->c[p][(g->h[p] + g->n[p]) % 128] = x; g->n[p]++; }
static void str(const G *g, int p, char *o) { for (int i = 0; i < g->n[p]; i++) o[i] = g->c[p][(g->h[p] + i) % 128]; o[g->n[p]] = 0; }
int main(void) { char line[512];
  while (fgets(line, sizeof line, stdin)) { char k[300]; if (sscanf(line, "%299s", k) != 1) continue; char *sl = strchr(k, '/'); if (!sl) continue;
    G g; memset(&g, 0, sizeof g); for (char *c = k; c < sl; c++) push(&g, 0, *c); for (char *c = sl + 1; *c; c++) push(&g, 1, *c);
    char s0a[128], s0b[128]; str(&g, 0, s0a); str(&g, 1, s0b); int p = 0, T = 0, nj = 0; char ev[4000]; int el = 0; ev[0] = 0;
    for (;;) { char pile[128]; int np = 0, need = 0, last = -1; int q = p; char prev = 0; int prevp = -1;
      for (;;) { if (g.n[q] == 0) goto over; char x = pop(&g, q); pile[np++] = x;
        if (pen(x)) { if (prev == 'J' && prevp != q && need == 1) { nj++; if (el < 3900) el += sprintf(ev + el, " %d:J>%c", T, x); }
          need = pen(x); last = q; prev = x; prevp = q; q ^= 1; continue; }
        prev = x; prevp = q;
        if (need) { need--; if (need == 0) { for (int i = 0; i < np; i++) push(&g, last, pile[i]); p = last; break; } }
        else q ^= 1; }
      T++; char a[128], b[128]; str(&g, p == 0 ? 0 : 1, a); str(&g, p == 0 ? 1 : 0, b);
      /* compare with start: mover p must be 0 orientation: key is mover/other */
      { char m[128], o[128]; str(&g, p, m); str(&g, p ^ 1, o); if (!strcmp(m, s0a) && !strcmp(o, s0b)) break; }
      if (T > 100000) break; }
    printf("%s %d %d %d%s\n", k, (int)(sl - k) + (int)strlen(sl + 1), T, nj, ev); continue;
    over: printf("%s END\n", k); }
  return 0; }

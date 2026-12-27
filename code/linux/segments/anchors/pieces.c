/* for each line "key n m0 W..." of a cycle with m0>=3: anchor W = first word (without the o/m tag). Play one period; at
   each boundary where the other hand == W, record the mover hand. Piece between consecutive visits = the mover's front
   prefix consumed (largest d with M_k[d:] a prefix of M_k+1). Print "W n | pieces of the tape at the first visit | tail". */
#define main cyckeys_main
#include "./code/linux/cyckeys.c"
#undef main
static void parse(const char *d, S *s) { const char *sl = strchr(d, '/'); s->n[0] = sl - d; s->n[1] = strlen(sl + 1); memcpy(s->c[0], d, s->n[0]); memcpy(s->c[1], sl + 1, s->n[1]); s->p = 0; }
int main(void) { static char line[8192];
  while (fgets(line, sizeof line, stdin)) { char key[200], W[100]; int n, m0; if (sscanf(line, "%199s %d %d %99s", key, &n, &m0, W) != 4) continue;
    char *w = W + 1; int wl = strlen(w); S s, s0; parse(key, &s); s0 = s; int guard = 0, nv = 0; static char M[4000][MAXN + 1]; int ml[4000];
    do { int m = s.p, o = m ^ 1; if (s.n[o] == wl && !memcmp(s.c[o], w, wl) && nv < 4000) { memcpy(M[nv], s.c[m], s.n[m]); ml[nv++] = s.n[m]; }
      if (!trick(&s)) break; } while (!eq(&s, &s0) && ++guard < 200000);
    if (nv < 1) { printf("%s %d NOVISIT\n", w, n); continue; }
    /* pieces consumed from the first visit's tape, following visits until the original front is used up */
    printf("%s %d %d |", w, n, nv); int used = 0;
    for (int k = 0; k + 1 < nv + 1 && used < ml[0]; k++) { int a = k, b = (k + 1) % nv; int d;
      for (d = 0; d <= ml[a]; d++) { int L = ml[a] - d; if (L <= ml[b] && !memcmp(M[a] + d, M[b], L)) break; }
      if (used + d > ml[0]) break; printf(" %.*s", d, M[0] + used); used += d; }
    printf(" | %.*s\n", ml[0] - used, M[0] + used); }
  return 0; }

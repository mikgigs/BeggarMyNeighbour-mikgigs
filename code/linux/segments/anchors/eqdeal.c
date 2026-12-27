/* per key: play one period; at every boundary with equal hands print "deal key" (mover's hand first) */
#define main cyckeys_main
#include "./code/linux/cyckeys.c"
#undef main
static void parse(const char *d, S *s) { const char *sl = strchr(d, '/'); s->n[0] = sl - d; s->n[1] = strlen(sl + 1); memcpy(s->c[0], d, s->n[0]); memcpy(s->c[1], sl + 1, s->n[1]); s->p = 0; }
int main(void) { static char line[512];
  while (fgets(line, sizeof line, stdin)) { char k[300]; if (sscanf(line, "%299s", k) != 1) continue; S s, s0; parse(k, &s); s0 = s; int g = 0;
    do { if (s.n[0] == s.n[1]) { int m = s.p, o = m ^ 1; printf("%.*s/%.*s %s\n", s.n[m], s.c[m], s.n[o], s.c[o], k); }
      if (!trick(&s)) break; } while (!eq(&s, &s0) && ++g < 200000); }
  return 0; }

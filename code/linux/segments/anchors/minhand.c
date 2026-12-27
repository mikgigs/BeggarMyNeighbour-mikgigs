/* per cycle key: play one period; m0 = smallest hand at any trick boundary; print "key n m0 W1 W2 ..." where Wi are the
   distinct smallest-hand words at size m0, prefixed m (smaller hand is the mover) or o (it is the other hand). */
#define main cyckeys_main
#include "./code/linux/cyckeys.c"
#undef main
static void parse(const char *d, S *s) { const char *sl = strchr(d, '/'); s->n[0] = sl - d; s->n[1] = strlen(sl + 1); memcpy(s->c[0], d, s->n[0]); memcpy(s->c[1], sl + 1, s->n[1]); s->p = 0; }
int main(void) { static char line[512]; char **buf = malloc((1 << 18) * sizeof(char *)); char **out = malloc((1 << 18) * sizeof(char *));
  for (;;) { long nb = 0; while (nb < (1 << 18) && fgets(line, sizeof line, stdin)) { char k[300]; if (sscanf(line, "%299s", k) == 1 && strchr(k, '/')) buf[nb++] = strdup(k); }
    if (!nb) break;
    #pragma omp parallel for schedule(dynamic, 256)
    for (long i = 0; i < nb; i++) { S s, s0; parse(buf[i], &s); s0 = s; int m0 = 99, nw = 0, guard = 0; char w[64][MAXN + 2];
      do { int m = s.p; for (int h = 0; h < 2; h++) { int L = s.n[h]; if (L > m0) continue; if (L < m0) { m0 = L; nw = 0; }
            char t[MAXN + 2]; t[0] = h == m ? 'm' : 'o'; memcpy(t + 1, s.c[h], L); t[L + 1] = 0; int dup = 0;
            for (int q = 0; q < nw; q++) if (!strcmp(w[q], t)) { dup = 1; break; } if (!dup && nw < 64) strcpy(w[nw++], t); }
        if (!trick(&s)) break; } while (!eq(&s, &s0) && ++guard < 200000);
      char *o = malloc(4096); int p = sprintf(o, "%s %d %d", buf[i], s0.n[0] + s0.n[1], m0); for (int q = 0; q < nw; q++) p += sprintf(o + p, " %s", w[q]); out[i] = o; free(buf[i]); }
    for (long i = 0; i < nb; i++) { puts(out[i]); free(out[i]); } }
  return 0; }

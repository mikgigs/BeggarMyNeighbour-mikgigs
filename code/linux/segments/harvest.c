/* harvest: for each cycle key (first field), play one period; at each trick boundary where the hand NOT to move is exactly
   "J-" and the hand to move (tape) = segments (each ending in its only J) + "-", output the segments (deduplicated). */
#define main cyckeys_main
#include "./code/linux/cyckeys.c"
#undef main
static void parse(const char *d, S *s) { const char *sl = strchr(d, '/'); s->n[0] = sl - d; s->n[1] = strlen(sl + 1); memcpy(s->c[0], d, s->n[0]); memcpy(s->c[1], sl + 1, s->n[1]); s->p = 0; }
int main(void) { static char line[512]; char **buf = malloc((1 << 20) * sizeof(char *)); int nt = omp_get_max_threads(); HS *hs = calloc(nt, sizeof(HS)); long tot = 0, hit = 0;
    for (;;) { long nb = 0; while (nb < (1 << 20) && fgets(line, sizeof line, stdin)) { char k[300]; if (line[0] != '#' && sscanf(line, "%299s", k) == 1 && strchr(k, '/')) buf[nb++] = strdup(k); }
        if (!nb) break; long h = 0;
        #pragma omp parallel for schedule(dynamic, 256) reduction(+:h)
        for (long i = 0; i < nb; i++) { S s, s0; parse(buf[i], &s); s0 = s; int guard = 0;
            do { int m = s.p, o = m ^ 1;
                if (s.n[o] == 2 && s.c[o][0] == 'J' && s.c[o][1] == '-' && s.n[m] >= 3 && s.c[m][s.n[m] - 1] == '-' && s.c[m][s.n[m] - 2] == 'J') { h++;
                    int st = 0; for (int t = 0; t < s.n[m] - 1; t++) if (s.c[m][t] == 'J') { char seg[MAXN + 1]; int L = t - st + 1; memcpy(seg, s.c[m] + st, L); seg[L] = 0; hs_add(&hs[omp_get_thread_num()], seg, 0, 1); st = t + 1; } }
                if (!trick(&s)) break; } while (!eq(&s, &s0) && ++guard < 200000);
            free(buf[i]); }
        tot += nb; hit += h; long d = 0; for (int q = 0; q < nt; q++) d += hs[q].n; fprintf(stderr, "%ld cycles, %ld J- boundaries, thread-segments %ld\n", tot, hit, d); }
    for (int q = 0; q < nt; q++) for (long i = 0; i < hs[q].cap; i++) if (hs[q].k[i]) puts(hs[q].k[i]);
    return 0; }

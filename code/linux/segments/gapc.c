/* gapc: per key (first field), play its cycle once; print "key pack n gap" with gap = n/2 - max over the cycle of the smaller hand */
#define main cyckeys_main
#include "./code/linux/cyckeys.c"
#undef main
static void parse(const char *d, S *s) { const char *sl = strchr(d, '/'); s->n[0] = sl - d; s->n[1] = strlen(sl + 1); memcpy(s->c[0], d, s->n[0]); memcpy(s->c[1], sl + 1, s->n[1]); s->p = 0; }
int main(void) { static char line[512]; char **buf = malloc(4000000 * sizeof(char *)); long nb;
    for (;;) { nb = 0; while (nb < 4000000 && fgets(line, sizeof line, stdin)) { char k[300]; if (sscanf(line, "%299s", k) == 1 && strchr(k, '/')) buf[nb++] = strdup(k); }
        if (!nb) break; char (*out)[160] = malloc(nb * 160);
        #pragma omp parallel for schedule(dynamic, 1024)
        for (long i = 0; i < nb; i++) { S s, s0; parse(buf[i], &s); s0 = s; int n = s.n[0] + s.n[1], best = 0, guard = 0;
            do { int m = s.n[0] < s.n[1] ? s.n[0] : s.n[1]; if (m > best) best = m; if (!trick(&s)) { best = -1; break; } } while (!eq(&s, &s0) && ++guard < 200000);
            char pk[40]; int q = 0; for (const char *c = buf[i]; *c; c++) if (*c == 'A' || *c == 'J' || *c == 'K' || *c == 'Q') pk[q++] = *c; pk[q] = 0;
            /* sort pack letters */ for (int a = 1; a < q; a++) for (int b = a; b > 0 && pk[b - 1] > pk[b]; b--) { char t = pk[b]; pk[b] = pk[b - 1]; pk[b - 1] = t; }
            snprintf(out[i], 160, "%s %s %d %d", buf[i], pk, n, best < 0 ? -1 : n / 2 - best); }
        for (long i = 0; i < nb; i++) { puts(out[i]); free(buf[i]); } free(out); }
    return 0; }

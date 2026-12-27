/* grow: read cycle keys / positions (P/Q, P to move), walk each cycle, insert one blank at every place of every hand of
   every position on it, play the result to its cycle and print the distinct new cycles: "key tricks". Only results of
   size n+1 that are cycles are kept. Build: gcc -O3 -march=native -fopenmp -o grow grow.c */
#define main cyckeys_main
#include "cyckeys.c"
#undef main
int main(void) {
    static char line[512]; char **in = malloc(1000000 * sizeof(char *)); long nin = 0;
    while (fgets(line, sizeof line, stdin)) { char *t = strtok(line, " \t\n"); if (t && strchr(t, '/')) in[nin++] = strdup(t); }
    int nt = omp_get_max_threads(); HS *hs = calloc(nt, sizeof(HS));
    #pragma omp parallel for schedule(dynamic, 1)
    for (long q = 0; q < nin; q++) {
        char key[2 * MAXN]; int T; if (!cyc_key(in[q], key, &T)) continue;
        S s; memset(&s, 0, sizeof s); char *sl = strchr(key, '/');
        s.n[0] = sl - key; memcpy(s.c[0], key, s.n[0]); s.n[1] = strlen(sl + 1); memcpy(s.c[1], sl + 1, s.n[1]); s.p = 0;
        for (int t = 0; t < T; t++) {
            for (int h = 0; h < 2; h++) for (int i = 0; i <= s.n[h]; i++) {
                if (s.n[0] + s.n[1] + 1 > MAXN - 1) continue;
                char d[2 * MAXN]; int k = 0, p = s.p;            /* mover first */
                for (int hh = 0; hh < 2; hh++) { int x = hh == 0 ? p : p ^ 1;
                    for (int j = 0; j <= s.n[x]; j++) { if (x == h && j == i) d[k++] = '-'; if (j < s.n[x]) d[k++] = s.c[x][j]; }
                    if (hh == 0) d[k++] = '/'; }
                d[k] = 0;
                char k2[2 * MAXN]; int T2; if (cyc_key(d, k2, &T2)) hs_add(&hs[omp_get_thread_num()], k2, T2, 1);
            }
            trick(&s);
        }
    }
    HS all = {0}; for (int q = 0; q < nt; q++) for (long i = 0; i < hs[q].cap; i++) if (hs[q].k[i]) hs_add(&all, hs[q].k[i], hs[q].T[i], hs[q].cnt[i]);
    for (long i = 0; i < all.cap; i++) if (all.k[i]) printf("%s %d\n", all.k[i], all.T[i]);
    fprintf(stderr, "inputs %ld -> distinct grown cycles %ld\n", nin, all.n);
    return 0;
}

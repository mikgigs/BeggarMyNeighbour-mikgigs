/* segcheck positions.txt census_list.txt: play each position to its cycle (cyckeys.c), collect distinct cycle keys;
   report: positions ending in a cycle / game over, distinct cycles, how many are in the census list, and print the
   cycles NOT in the list ("NEW key period"). */
#define main cyckeys_main
#include "../cyckeys.c"
#undef main
static int hs_has(const HS *h, const char *key) { if (!h->cap) return 0; unsigned long long x = hs_h(key) & (h->cap - 1);
    while (h->k[x]) { if (!strcmp(h->k[x], key)) return 1; x = (x + 1) & (h->cap - 1); } return 0; }
int main(int argc, char **argv) {
    HS cen = {0}; FILE *f = fopen(argv[2], "r"); char line[512];
    while (fgets(line, 512, f)) { char k[300]; if (sscanf(line, "%299s", k) == 1) hs_add(&cen, k, 0, 1); } fclose(f);
    f = fopen(argv[1], "r"); char **ps = malloc(4000000 * sizeof(char *)); long np = 0;
    while (fgets(line, 512, f)) { line[strcspn(line, "\n")] = 0; ps[np++] = strdup(line); } fclose(f);
    HS got = {0}; long cyc = 0, over = 0;
    #pragma omp parallel for schedule(dynamic, 256) reduction(+:cyc, over)
    for (long i = 0; i < np; i++) { char k[2 * MAXN + 2]; int T;
        if (!cyc_key(ps[i], k, &T)) { over++; continue; } cyc++;
        #pragma omp critical
        hs_add(&got, k, T, 1); }
    long in = 0, out = 0; for (long i = 0; i < got.cap; i++) if (got.k[i]) { if (hs_has(&cen, got.k[i])) in++; else { out++; printf("NEW %s %d\n", got.k[i], got.T[i]); } }
    long miss = 0; for (long i = 0; i < cen.cap; i++) if (cen.k[i] && !hs_has(&got, cen.k[i])) { miss++; if (getenv("MISS")) printf("MISS %s\n", cen.k[i]); }
    fprintf(stderr, "positions %ld: cycle %ld, game over %ld; distinct cycles %ld: in census list %ld, NOT in list %ld; census cycles not produced %ld of %ld\n", np, cyc, over, got.n, in, out, miss, cen.n);
    return 0; }

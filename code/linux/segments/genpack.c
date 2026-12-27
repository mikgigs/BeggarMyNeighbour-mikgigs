/* genpack: streaming segment generator (segment combination theorem, README).
   For every pack with J = 2..4 Jacks and Q/K/A counts q,k,a <= RHI with RLO <= max(q,k,a): every position
   "s1 .. s_{J-1} - / J-" (tape leads) built from periodic segments of POOL whose courts add up to the pack, size <= NMAX
   (3 segments in both cyclic orders), is played to its cycle (cyckeys.c) and named by the bank key; distinct per pack.
   Output per pack: "# pack PK positions P over G cycles C" then "key tricks count" lines.
   Usage: genpack POOL RLO RHI [NMAX=52]   env PACK=<pack> (only this pack), JONLY=<2|3|4>
   Build: gcc -O3 -march=native -fopenmp -o genpack genpack.c
   Stages (2026-12-10 estimate, positions): RLO=RHI=5 ~2.7e9; RLO=RHI=6 ~8.3e10; RLO=7 RHI=8 ~1.5e12. */
#define main cyckeys_main
#include "../cyckeys.c"
#undef main
#define NV 729
static char **seg; static int *slen; static int nseg;
static int *grp[NV], gn[NV];
static int vid(int q, int k, int a) { return (q * 9 + k) * 9 + a; }
static int cmplen(const void *x, const void *y) { return slen[*(const int *)x] - slen[*(const int *)y]; }
typedef struct { int v, w, u, xi; } Item;
static void hs_free(HS *h) { for (long i = 0; i < h->cap; i++) free(h->k[i]); free(h->k); free(h->cnt); free(h->T); memset(h, 0, sizeof *h); }
int main(int argc, char **argv) {
    if (argc < 4) { fprintf(stderr, "usage: genpack POOL RLO RHI [NMAX]\n"); return 1; }
    int RLO = atoi(argv[2]), RHI = atoi(argv[3]), NMAX = argc > 4 ? atoi(argv[4]) : 52, B = NMAX - 3;
    const char *only = getenv("PACK"); int jonly = getenv("JONLY") ? atoi(getenv("JONLY")) : 0;
    FILE *f = fopen(argv[1], "r"); char line[512]; int cap = 1 << 16; seg = malloc(cap * sizeof(char *)); slen = malloc(cap * sizeof(int));
    while (fgets(line, sizeof line, f)) { char s[300]; if (sscanf(line, "%299s", s) != 1 || s[0] == '#') continue;
        /* a line may be "period segment": take the last field that ends in J */
        char *last = s; char *tok = strtok(line, " \t\n"); while (tok) { if (tok[strlen(tok) - 1] == 'J') last = tok; tok = strtok(NULL, " \t\n"); }
        if (nseg == cap) { cap *= 2; seg = realloc(seg, cap * sizeof(char *)); slen = realloc(slen, cap * sizeof(int)); }
        int L = strlen(last); if (L > B) continue; int q = 0, k = 0, a = 0; for (int i = 0; i < L; i++) { q += last[i] == 'Q'; k += last[i] == 'K'; a += last[i] == 'A'; }
        if (q > 8 || k > 8 || a > 8) continue; seg[nseg] = strdup(last); slen[nseg] = L; gn[vid(q, k, a)]++; nseg++; }
    fclose(f);
    for (int v = 0; v < NV; v++) grp[v] = malloc((gn[v] + 1) * sizeof(int)), gn[v] = 0;
    for (int i = 0; i < nseg; i++) { int q = 0, k = 0, a = 0; for (int t = 0; seg[i][t]; t++) { q += seg[i][t] == 'Q'; k += seg[i][t] == 'K'; a += seg[i][t] == 'A'; } int v = vid(q, k, a); grp[v][gn[v]++] = i; }
    for (int v = 0; v < NV; v++) qsort(grp[v], gn[v], sizeof(int), cmplen);
    int nt = omp_get_max_threads(); HS *hs = calloc(nt, sizeof(HS)); long totpos = 0, totcyc = 0; int npk = 0;
    fprintf(stderr, "segments %d, threads %d, RLO %d RHI %d NMAX %d\n", nseg, nt, RLO, RHI, NMAX);
    for (int J = 2; J <= 4; J++) { if (jonly && J != jonly) continue;
    for (int q = 0; q <= RHI; q++) for (int k = 0; k <= RHI; k++) for (int a = 0; a <= RHI; a++) {
        int mx = q > k ? q : k; if (a > mx) mx = a; if (mx < RLO) continue;
        char pk[64]; int pl = 0; for (int i = 0; i < a; i++) pk[pl++] = 'A'; for (int i = 0; i < J; i++) pk[pl++] = 'J'; for (int i = 0; i < k; i++) pk[pl++] = 'K'; for (int i = 0; i < q; i++) pk[pl++] = 'Q'; pk[pl] = 0;
        if (only && strcmp(only, pk)) continue;
        /* work items */
        long ni = 0, ci = 1024; Item *it = malloc(ci * sizeof(Item));
        #define ADD(V, W, U, X) do { if (ni == ci) { ci *= 2; it = realloc(it, ci * sizeof(Item)); } it[ni++] = (Item){V, W, U, X}; } while (0)
        int tv = vid(q, k, a);
        if (J == 2) { for (int x = 0; x < gn[tv]; x++) ADD(tv, -1, -1, x); }
        else for (int v = 0; v < NV; v++) { if (!gn[v]) continue; int vq = v / 81, vk = v / 9 % 9, va = v % 9;
            if (J == 3) { int wq = q - vq, wk = k - vk, wa = a - va; if (wq < 0 || wk < 0 || wa < 0) continue; int w = vid(wq, wk, wa); if (w < v || !gn[w]) continue;
                for (int x = 0; x < gn[v]; x++) { if (slen[grp[v][x]] + slen[grp[w][0]] > B) break; ADD(v, w, -1, x); } }
            else for (int w = v; w < NV; w++) { if (!gn[w]) continue; int wq = w / 81, wk = w / 9 % 9, wa = w % 9;
                int uq = q - vq - wq, uk = k - vk - wk, ua = a - va - wa; if (uq < 0 || uk < 0 || ua < 0) continue; int u = vid(uq, uk, ua); if (u < w || !gn[u]) continue;
                for (int x = 0; x < gn[v]; x++) { if (slen[grp[v][x]] + slen[grp[w][0]] + slen[grp[u][0]] > B) break; ADD(v, w, u, x); } } }
        long pos = 0, over = 0;
        #pragma omp parallel for schedule(dynamic, 1) reduction(+:pos, over)
        for (long ii = 0; ii < ni; ii++) { Item m = it[ii]; HS *h = &hs[omp_get_thread_num()]; char p[160], key[2 * MAXN + 2]; int T;
            int xs = grp[m.v][m.xi]; int lx = slen[xs];
            if (J == 2) { int n = sprintf(p, "%s-/J-", seg[xs]); (void)n; pos++; if (cyc_key(p, key, &T)) hs_add(h, key, T, 1); else over++; continue; }
            int y0 = (m.v == m.w) ? m.xi : 0;
            for (int y = y0; y < gn[m.w]; y++) { int ys = grp[m.w][y]; int ly = slen[ys];
                if (J == 3) { if (lx + ly > B) break; sprintf(p, "%s%s-/J-", seg[xs], seg[ys]); pos++; if (cyc_key(p, key, &T)) hs_add(h, key, T, 1); else over++; continue; }
                if (lx + ly + slen[grp[m.u][0]] > B) break;
                int z0 = (m.w == m.u) ? y : 0;
                for (int z = z0; z < gn[m.u]; z++) { int zs = grp[m.u][z]; if (lx + ly + slen[zs] > B) break;
                    sprintf(p, "%s%s%s-/J-", seg[xs], seg[ys], seg[zs]); pos++; if (cyc_key(p, key, &T)) hs_add(h, key, T, 1); else over++;
                    sprintf(p, "%s%s%s-/J-", seg[xs], seg[zs], seg[ys]); pos++; if (cyc_key(p, key, &T)) hs_add(h, key, T, 1); else over++; } } }
        free(it);
        for (int t = 1; t < nt; t++) { for (long i = 0; i < hs[t].cap; i++) if (hs[t].k[i]) hs_add(&hs[0], hs[t].k[i], hs[t].T[i], hs[t].cnt[i]); hs_free(&hs[t]); }
        if (pos) { printf("# pack %s positions %ld over %ld cycles %ld\n", pk, pos, over, hs[0].n);
            for (long i = 0; i < hs[0].cap; i++) if (hs[0].k[i]) printf("%s %d %ld\n", hs[0].k[i], hs[0].T[i], hs[0].cnt[i]); fflush(stdout);
            totpos += pos; totcyc += hs[0].n; npk++; fprintf(stderr, "%s J=%d: positions %ld, over %ld, cycles %ld (total %ld positions, %ld cycles, %d packs)\n", pk, J, pos, over, hs[0].n, totpos, totcyc, npk); }
        hs_free(&hs[0]); } }
    fprintf(stderr, "TOTAL packs %d positions %ld cycles %ld\n", npk, totpos, totcyc); return 0; }

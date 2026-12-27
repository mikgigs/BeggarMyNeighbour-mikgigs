/* kcount (kmine with counts, u64 per code) PACK N1 N2 files...: class cycles (m0 = 2, no Jack answered at once in the period), every hand at every trick
   boundary: which words over {-,J,C} (C = Q/K/A) of length 1..KMAX occur anywhere / as the hand's prefix / as its suffix.
   Writes the occurrence sets (base-3 codes) to kmine_{any,pre,suf}.bin: KMAX+1 bitsets. Streams; OpenMP, thread-local sets. */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <omp.h>
#define MAXN 72
#define KMAX 10
static int pen(int c) { return c == 'J' ? 1 : c == 'Q' ? 2 : c == 'K' ? 3 : c == 'A' ? 4 : 0; }
typedef struct { unsigned char c[2][MAXN]; int n[2]; int p; } S;
static int trick(S *s, int *j0) {
    unsigned char pile[MAXN]; int np = 0, battle = 0, to = 1, p = s->p, h0[2] = {0, 0}, last = 0, paid = 0;
    while (to > 0) { if (h0[p] >= s->n[p]) return 0; int c = s->c[p][h0[p]++]; pile[np++] = c;
        if (c == '-') { if (battle) { to--; paid++; } else p ^= 1; }
        else { if (battle && paid == 0 && last == 'J') *j0 = 1; battle = 1; to = pen(c); p ^= 1; last = c; paid = 0; } }
    int win = p ^ 1;
    for (int q = 0; q < 2; q++) { memmove(s->c[q], s->c[q] + h0[q], s->n[q] - h0[q]); s->n[q] -= h0[q]; }
    memcpy(s->c[win] + s->n[win], pile, np); s->n[win] += np; s->p = win; return np; }
static int eq(const S *a, const S *b) { return a->p == b->p && a->n[0] == b->n[0] && !memcmp(a->c[0], b->c[0], a->n[0]) && !memcmp(a->c[1], b->c[1], a->n[1]); }
static int P3[KMAX + 1];
static inline int dig(int c) { return c == '-' ? 0 : c == 'J' ? 1 : 2; }
int main(int argc, char **argv) {
    const char *PACK = argv[1]; int N1 = atoi(argv[2]), N2 = atoi(argv[3]);
    P3[0] = 1; for (int k = 1; k <= KMAX; k++) P3[k] = 3 * P3[k - 1];
    int nt = omp_get_max_threads(); size_t setsz = 0; for (int k = 1; k <= KMAX; k++) setsz += P3[k];
    unsigned int *SET[3]; for (int t = 0; t < 3; t++) SET[t] = calloc((size_t)nt * setsz, sizeof(unsigned int));
    size_t off[KMAX + 1]; off[1] = 0; for (int k = 2; k <= KMAX; k++) off[k] = off[k - 1] + P3[k - 1];
    long ncls = 0, nall = 0;
    enum { B = 200000 }; char **keys = malloc(B * sizeof(char *)); int nb;
    for (int f = 4; f < argc; f++) { char cmd[600]; snprintf(cmd, 600, "zcat %s", argv[f]); FILE *z = popen(cmd, "r"); char line[512]; int eof = 0;
        while (!eof) { nb = 0;
            while (nb < B) { if (!fgets(line, 512, z)) { eof = 1; break; } char key[300], pack[40]; int n;
                if (sscanf(line, "%299s %39s %d", key, pack, &n) != 3 || strcmp(pack, PACK) || n < N1 || n > N2) continue; keys[nb++] = strdup(key); }
            #pragma omp parallel for schedule(dynamic, 64) reduction(+:ncls,nall)
            for (int q = 0; q < nb; q++) {
                int t = omp_get_thread_num(); unsigned int *A = SET[0] + (size_t)t * setsz, *Pp = SET[1] + (size_t)t * setsz, *Sf = SET[2] + (size_t)t * setsz;
                S s; memset(&s, 0, sizeof s); char *sl = strchr(keys[q], '/'); s.n[0] = sl - keys[q]; memcpy(s.c[0], keys[q], s.n[0]);
                s.n[1] = strlen(sl + 1); memcpy(s.c[1], sl + 1, s.n[1]); s.p = 0;
                S st = s; int m = 999, T = 0, j0 = 0;
                do { for (int h = 0; h < 2; h++) if (s.n[h] < m) m = s.n[h]; if (!trick(&s, &j0)) break; T++; } while (!eq(&s, &st) && T < 400000);
                nall++; free(keys[q]); if (m != 2 || j0) continue; ncls++;
                s = st; int TT = T;
                for (int tr = 0; tr < TT; tr++) {
                    for (int h = 0; h < 2; h++) { const unsigned char *w = s.c[h]; int L = s.n[h];
                        for (int i = 0; i < L; i++) { int code = 0; for (int k = 1; k <= KMAX && i + k <= L; k++) { code = code * 3 + dig(w[i + k - 1]); A[off[k] + code]++; if (i == 0) Pp[off[k] + code]++; if (i + k == L) Sf[off[k] + code]++; } } }
                    int dummy = 0; trick(&s, &dummy); }
            }
            fprintf(stderr, "%ld cycles read, %ld in class\n", nall, ncls);
        }
        pclose(z); }
    const char *NM[3] = {"kcnt_any.bin", "kcnt_pre.bin", "kcnt_suf.bin"};
    for (int u = 0; u < 3; u++) { unsigned long *R = calloc(setsz, sizeof(unsigned long)); for (int t = 0; t < nt; t++) for (size_t i = 0; i < setsz; i++) R[i] += SET[u][(size_t)t * setsz + i];
        FILE *o = fopen(NM[u], "wb"); fwrite(R, sizeof(unsigned long), setsz, o); fclose(o); }
    return 0; }

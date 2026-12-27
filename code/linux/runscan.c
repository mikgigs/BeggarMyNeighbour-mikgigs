// Skeleton scan: keep a family's court order at a J- junction, vary EVERY blank run of the big hand within +-R of the
// family's values, keep only totals of exactly N cards, try every placement of the K/A cards over the K/A slots,
// play from the junction (big hand leads, small hand J-). Positions that return to themselves are loops; games that
// pass CAP cards are candidates (check with cycles.py).
// Usage: runscan N COURTS RUNS R THREADS OUT
//   COURTS: big-hand courts in order, e.g. AJKQAQKQAKJ; RUNS: comma list, one more than the courts (runs before each
//   court and the final run), e.g. 2,5,2,3,10,4,4,0,1,1,2,1
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
#include <omp.h>
#define CAP 20000

static int nc, nr, base[32], R, N, smallN = 2;
static uint8_t courts[32];
static int kaSlots[16], nka, nK;
static FILE *out;
static long long games = 0, hits = 0;

static int play(const uint8_t *big, int nb) {
    uint8_t h[2][64]; int hd[2] = {0, 0}, ln[2] = {nb, 2};
    memcpy(h[0], big, nb); h[1][0] = 1; h[1][1] = 0;
    uint8_t pile[64]; int mover = 0, cards = 0;
    for (;;) {
        int np = 0, owed = 1, pay = 0;
        while (owed > 0) {
            if (!ln[mover]) return 0;
            uint8_t c = h[mover][hd[mover]]; hd[mover] = (hd[mover] + 1) & 63; ln[mover]--;
            pile[np++] = c; cards++;
            if (c) { owed = c; pay = 1; mover ^= 1; } else if (pay) owed--; else mover ^= 1;
        }
        mover ^= 1;
        int t = (hd[mover] + ln[mover]) & 63;
        for (int i = 0; i < np; i++) { h[mover][t] = pile[i]; t = (t + 1) & 63; }
        ln[mover] += np;
        if (!ln[0] || !ln[1]) return 0;
        if (mover == 0 && ln[0] == nb && ln[1] == 2 && h[1][hd[1]] == 1 && h[1][(hd[1] + 1) & 63] == 0) {
            int same = 1;
            for (int i = 0; i < nb && same; i++) same = h[0][(hd[0] + i) & 63] == big[i];
            if (same) return 1;
        }
        if (cards > CAP) return 2;
    }
}

static void emit(const uint8_t *big, int nb, int res) {
    char s[80]; int p = 0;
    for (int i = 0; i < nb; i++) s[p++] = "-JQKA"[big[i]];
    s[p] = 0;
    #pragma omp critical
    { fprintf(out, "%s/J- %s\n", s, res == 1 ? "loop" : "cap"); fflush(out); hits++; }
}

// enumerate K/A placements (bitmask over nka slots with nK kings)
static void try_runs(const int *runs) {
    uint8_t big[64]; int nb = 0, pos[32];
    for (int i = 0; i < nr; i++) {
        for (int j = 0; j < runs[i]; j++) big[nb++] = 0;
        if (i < nc) { pos[i] = nb; big[nb++] = courts[i]; }
    }
    long long g = 0;
    for (int m = 0; m < (1 << nka); m++) {
        if (__builtin_popcount(m) != nK) continue;
        for (int s = 0; s < nka; s++) big[pos[kaSlots[s]]] = (m >> s) & 1 ? 3 : 4;
        int r = play(big, nb); g++;
        if (r) emit(big, nb, r);
    }
    #pragma omp atomic
    games += g;
}

int main(int argc, char **argv) {
    if (argc < 7) { fprintf(stderr, "usage\n"); return 1; }
    N = atoi(argv[1]); const char *cs = argv[2]; R = atoi(argv[4]); int th = atoi(argv[5]);
    nc = strlen(cs); nka = 0; nK = 0;
    for (int i = 0; i < nc; i++) {
        char c = cs[i]; courts[i] = c == 'J' ? 1 : c == 'Q' ? 2 : c == 'K' ? 3 : 4;
        if (c == 'K' || c == 'A') { kaSlots[nka++] = i; nK += c == 'K'; }
    }
    nr = 0; for (char *t = strtok(argv[3], ","); t; t = strtok(0, ",")) base[nr++] = atoi(t);
    if (nr != nc + 1) { fprintf(stderr, "need %d runs\n", nc + 1); return 1; }
    int blanksTarget = N - 2 - nc;   // big hand blanks; small hand is J-
    out = fopen(argv[6], "w");
    // enumerate offsets d_i in [-R, R] with base_i + d_i >= 0 and sum = blanksTarget, parallel over the first two runs
    int lo[32], hi[32];
    for (int i = 0; i < nr; i++) { lo[i] = base[i] - R < 0 ? 0 : base[i] - R; hi[i] = base[i] + R; }
    int suffixMin[33] = {0}, suffixMax[33] = {0};
    for (int i = nr - 1; i >= 0; i--) { suffixMin[i] = suffixMin[i + 1] + lo[i]; suffixMax[i] = suffixMax[i + 1] + hi[i]; }
    int span0 = hi[0] - lo[0] + 1, span1 = hi[1] - lo[1] + 1;
    #pragma omp parallel for schedule(dynamic) num_threads(th)
    for (int top = 0; top < span0 * span1; top++) {
        int runs[32]; runs[0] = lo[0] + top / span1; runs[1] = lo[1] + top % span1;
        int rem = blanksTarget - runs[0] - runs[1];
        if (rem < suffixMin[2] || rem > suffixMax[2]) continue;
        // iterative DFS over runs 2..nr-1
        int i = 2; runs[2] = lo[2] - 1; int left[33]; left[2] = rem;
        while (i >= 2) {
            runs[i]++;
            if (runs[i] > hi[i] || runs[i] > left[i]) { i--; continue; }
            int l = left[i] - runs[i];
            if (i == nr - 1) { if (l == 0) try_runs(runs); continue; }
            if (l < suffixMin[i + 1] || l > suffixMax[i + 1]) continue;
            left[i + 1] = l; i++; runs[i] = lo[i] - 1;
        }
    }
    fclose(out);
    printf("N=%d courts=%s R=%d games=%lld hits=%lld\n", N, cs, R, games, hits);
    return 0;
}

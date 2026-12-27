// Random equal deals of a pack with any multiset of courts, on all CPU cores. Games passing CAP cards are candidates
// (replay them with verify.py). Stops after SAMPLES deals or after STOP_HITS candidates.
// Usage: subset_sample N COURTS SAMPLES STOP_HITS SEED OUT      e.g. subset_sample 52 JJJQQQKKK 1000000000 20 1 out.txt
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
#include <omp.h>

#define CAP 30000

static inline uint64_t rng(uint64_t *s) {  // splitmix64
    uint64_t z = (*s += 0x9e3779b97f4a7c15ULL);
    z = (z ^ (z >> 30)) * 0xbf58476d1ce4e5b9ULL; z = (z ^ (z >> 27)) * 0x94d049bb133111ebULL;
    return z ^ (z >> 31);
}

static int play(const uint8_t *deck, int n) {
    uint8_t h[2][64]; int hd[2] = {0, 0}, ln[2], half = n / 2;
    for (int i = 0; i < half; i++) { h[0][i] = deck[i]; h[1][i] = deck[half + i]; }
    ln[0] = ln[1] = half;
    uint8_t pile[64]; int mover = 0, cards = 0;
    for (;;) {
        int np = 0, owed = 1, pay = 0;
        while (owed > 0) {
            if (ln[mover] == 0) return cards;
            uint8_t c = h[mover][hd[mover]]; hd[mover] = (hd[mover] + 1) & 63; ln[mover]--;
            pile[np++] = c; cards++;
            if (c) { owed = c; pay = 1; mover ^= 1; }
            else if (pay) owed--;
            else mover ^= 1;
        }
        mover ^= 1;
        int t = (hd[mover] + ln[mover]) & 63;
        for (int i = 0; i < np; i++) { h[mover][t] = pile[i]; t = (t + 1) & 63; }
        ln[mover] += np;
        if (!ln[0] || !ln[1]) return cards;
        if (cards > CAP) return -1;
    }
}

int main(int argc, char **argv) {
    if (argc < 7) { fprintf(stderr, "usage\n"); return 1; }
    int n = atoi(argv[1]); const char *courts = argv[2];
    long long samples = atoll(argv[3]); long long stop = atoll(argv[4]); uint64_t seed = strtoull(argv[5], 0, 10);
    uint8_t base[64] = {0}; int k = strlen(courts);
    for (int i = 0; i < k; i++) base[i] = courts[i] == 'J' ? 1 : courts[i] == 'Q' ? 2 : courts[i] == 'K' ? 3 : 4;
    FILE *f = fopen(argv[6], "w");
    long long hits = 0, done = 0; int longest = 0;
    #pragma omp parallel reduction(+:done) reduction(max:longest)
    {
        uint64_t s = seed * 1000003ULL + omp_get_thread_num() * 0x1234567ULL + 17;
        uint8_t d[64];
        int nt = omp_get_num_threads();
        long long mine = samples / nt;
        for (long long it = 0; it < mine; it++) {
            if ((it & 0xffff) == 0) { long long hh;
                #pragma omp atomic read
                hh = hits;
                if (hh >= stop) break; }
            memcpy(d, base, n);
            for (int i = n - 1; i > 0; i--) { int j = rng(&s) % (i + 1); uint8_t t = d[i]; d[i] = d[j]; d[j] = t; }
            int c = play(d, n); done++;
            if (c < 0) {
                char buf[80]; int p = 0;
                for (int i = 0; i < n; i++) { if (i == n / 2) buf[p++] = '/'; buf[p++] = "-JQKA"[d[i]]; }
                buf[p] = 0;
                #pragma omp critical
                { fprintf(f, "%s\n", buf); fflush(f); hits++; }
            } else if (c > longest) longest = c;
        }
    }
    fclose(f);
    printf("n=%d courts=%s sampled=%lld candidates=%lld longest_seen=%d\n", n, courts, done, hits, longest);
    return 0;
}

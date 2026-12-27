// Frame enumeration: leader hand = FRAME + X + SUFFIX, other hand = OTHER, leader moves first.
// X runs over all arrangements of a multiset of '-', 'J', 'Q', 'K', 'A' (counts given).
// Each position is played (rules as process_skeleton.loop_of); games still running after CAP cards are candidates.
// Usage: frame_enum FRAME SUFFIX OTHER nBlank nJ nQ nK nA CAP NCHUNKS OUTPREFIX
// Resumable: chunk c is skipped if OUTPREFIX.c.done exists. Candidates: OUTPREFIX.c.cand (one X per line).
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
#include <omp.h>
#include <unistd.h>
#include <time.h>

static const char SYM[5] = {'-', 'J', 'Q', 'K', 'A'};
static int PEN[5] = {0, 1, 2, 3, 4};
static uint64_t C[64][64]; // binomials

static uint64_t multinom(const int *cnt) {
    uint64_t r = 1; int tot = 0;
    for (int s = 0; s < 5; s++) { tot += cnt[s]; r *= C[tot][cnt[s]]; }
    return r;
}

// unrank: idx-th arrangement (lexicographic over SYM order) of multiset cnt into out
static void unrank(uint64_t idx, const int *cnt0, int len, int *out) {
    int cnt[5]; memcpy(cnt, cnt0, sizeof cnt);
    for (int i = 0; i < len; i++) {
        for (int s = 0; s < 5; s++) {
            if (!cnt[s]) continue;
            cnt[s]--;
            uint64_t m = multinom(cnt);
            if (idx < m) { out[i] = s; break; }
            idx -= m; cnt[s]++;
        }
    }
}

// next arrangement in lexicographic order (std::next_permutation on ints); returns 0 at the end
static int next_perm(int *a, int n) {
    int i = n - 2;
    while (i >= 0 && a[i] >= a[i + 1]) i--;
    if (i < 0) return 0;
    int j = n - 1;
    while (a[j] <= a[i]) j--;
    int t = a[i]; a[i] = a[j]; a[j] = t;
    for (int l = i + 1, r = n - 1; l < r; l++, r--) { t = a[l]; a[l] = a[r]; a[r] = t; }
    return 1;
}

#define QN 128
typedef struct { unsigned char c[QN]; int h, n; } Q;
static inline void push(Q *q, unsigned char x) { q->c[(q->h + q->n) & (QN - 1)] = x; q->n++; }
static inline unsigned char pop(Q *q) { unsigned char x = q->c[q->h]; q->h = (q->h + 1) & (QN - 1); q->n--; return x; }

// returns cards played; >= cap means still running
static long play(const int *h0, int n0, const int *h1, int n1, long cap) {
    Q q[2]; q[0].h = q[0].n = q[1].h = q[1].n = 0;
    for (int i = 0; i < n0; i++) push(&q[0], (unsigned char)h0[i]);
    for (int i = 0; i < n1; i++) push(&q[1], (unsigned char)h1[i]);
    int p = 0; long cards = 0;
    unsigned char pile[64];
    while (q[0].n && q[1].n) {
        int np = 0, battle = 0, to_play = 1;
        while (to_play > 0) {
            if (!q[p].n) return cards;          // player to play is out: game ends
            unsigned char c = pop(&q[p]);
            pile[np++] = c; cards++;
            if (c == 0) { if (battle) to_play--; else p ^= 1; }
            else { battle = 1; to_play = PEN[c]; p ^= 1; }
        }
        p ^= 1;
        for (int i = 0; i < np; i++) push(&q[p], pile[i]);
        if (cards >= cap) return cards;
    }
    return cards;
}

static int sym_of(char ch) { for (int s = 0; s < 5; s++) if (SYM[s] == ch) return s; fprintf(stderr, "bad card %c\n", ch); exit(1); }

int main(int argc, char **argv) {
    if (argc != 12) { fprintf(stderr, "usage: FRAME SUFFIX OTHER nBlank nJ nQ nK nA CAP NCHUNKS OUTPREFIX\n"); return 1; }
    for (int n = 0; n < 64; n++) { C[n][0] = 1; for (int k = 1; k <= n; k++) C[n][k] = C[n - 1][k - 1] + (k <= n - 1 ? C[n - 1][k] : 0); }
    const char *frame = argv[1], *suffix = argv[2], *other = argv[3];
    int cnt[5]; for (int s = 0; s < 5; s++) cnt[s] = atoi(argv[4 + s]);
    long cap = atol(argv[9]); int nchunks = atoi(argv[10]); const char *pre = argv[11];
    int fl = strlen(frame), sl = strlen(suffix), ol = strlen(other), xl = 0;
    for (int s = 0; s < 5; s++) xl += cnt[s];
    int n0 = fl + xl + sl;
    if (n0 > 100 || ol > 100) { fprintf(stderr, "too long\n"); return 1; }
    int f[100], sfx[100], oth[100];
    for (int i = 0; i < fl; i++) f[i] = sym_of(frame[i]);
    for (int i = 0; i < sl; i++) sfx[i] = sym_of(suffix[i]);
    for (int i = 0; i < ol; i++) oth[i] = sym_of(other[i]);
    uint64_t total = multinom(cnt);
    fprintf(stderr, "arrangements %llu, hand sizes %d/%d, %d chunks, %d threads\n", (unsigned long long)total, n0, ol, nchunks, omp_get_max_threads());
    time_t t0 = time(NULL);
    int chunks_done = 0; long long cand_total = 0;
    #pragma omp parallel for schedule(dynamic, 1) reduction(+:cand_total)
    for (int c = 0; c < nchunks; c++) {
        char path[512]; snprintf(path, sizeof path, "%s.%d.done", pre, c);
        if (access(path, F_OK) == 0) continue;
        uint64_t lo = total * (uint64_t)c / nchunks, hi = total * (uint64_t)(c + 1) / nchunks;
        if (lo >= hi) { FILE *d = fopen(path, "w"); fclose(d); continue; }
        int x[64], h0[128];
        unrank(lo, cnt, xl, x);
        char cp[512]; snprintf(cp, sizeof cp, "%s.%d.cand", pre, c);
        FILE *out = fopen(cp, "w");
        long long nc = 0;
        for (uint64_t i = lo; i < hi; i++) {
            memcpy(h0, f, fl * sizeof(int));
            memcpy(h0 + fl, x, xl * sizeof(int));
            memcpy(h0 + fl + xl, sfx, sl * sizeof(int));
            long r = play(h0, n0, oth, ol, cap);
            if (r >= cap) {
                char buf[80]; for (int k = 0; k < xl; k++) buf[k] = SYM[x[k]]; buf[xl] = 0;
                fprintf(out, "%s\n", buf); nc++;
            }
            if (i + 1 < hi) next_perm(x, xl);
        }
        fclose(out);
        FILE *d = fopen(path, "w"); fprintf(d, "%lld\n", nc); fclose(d);
        cand_total += nc;
        #pragma omp critical
        {
            chunks_done++;
            double el = difftime(time(NULL), t0);
            fprintf(stderr, "chunk %d done (%d/%d this run), candidates %lld, %.0fs, ETA %.0fs\n", c, chunks_done, nchunks, nc, el,
                    el / chunks_done * (nchunks - chunks_done));
        }
    }
    fprintf(stderr, "finished, candidates this run %lld\n", cand_total);
    return 0;
}

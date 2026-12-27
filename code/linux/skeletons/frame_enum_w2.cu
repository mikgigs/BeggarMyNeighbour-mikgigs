// GPU frame enumeration with a WILD court W (symbol 5): a court whose payment never completes (penalty 99).
// By the per-card exchange lemma a cycle with W's, each paid at most d blanks, is a real cycle for every rank with penalty > d.
// Leader hand = FRAME + X + SUFFIX, other hand = OTHER, leader moves first. X runs over all arrangements of a multiset
// of '-', 'J', 'Q', 'K', 'A'. Games still running after CAP cards are candidates (replay them exactly afterwards).
// Usage: frame_enum_w FRAME SUFFIX OTHER nBlank nJ nQ nK nA nW CAP NCHUNKS OUTPREFIX [START]  (START 1: OTHER plays first)
// Resumable per chunk (OUTPREFIX.c.done); candidates in OUTPREFIX.c.cand, one X per line.
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <cstdint>
#include <ctime>
#include <vector>
#include <unistd.h>

#define PER_THREAD 2048
#define MAXX 48
#define MAXC 4096           // candidate slots per launch

__constant__ uint64_t dC[64][64];
__constant__ unsigned char dFrame[64], dSfx[64], dOth[64];
#define NSYM 6
__constant__ int dFl, dSl, dOl, dXl, dCnt[NSYM];
__constant__ long long dCap;
__constant__ int dStart;   // 0: leader (FRAME+X+SUFFIX) plays first, 1: OTHER plays first
static uint64_t hC[64][64];

__host__ __device__ static inline int pen(int c) { return c == 5 ? 4 : c; }   // W: at most 3 blanks (Ace limit)   // symbols: 0 '-', 1 J, 2 Q, 3 K, 4 A, 5 W

__host__ __device__ static uint64_t multinom(const int *cnt, const uint64_t (*C)[64]) {
    uint64_t r = 1; int tot = 0;
    for (int s = 0; s < NSYM; s++) { tot += cnt[s]; r *= C[tot][cnt[s]]; }
    return r;
}

__host__ __device__ static void unrank(uint64_t idx, const int *cnt0, int len, unsigned char *out, const uint64_t (*C)[64]) {
    int cnt[NSYM]; for (int s = 0; s < NSYM; s++) cnt[s] = cnt0[s];
    for (int i = 0; i < len; i++) {
        for (int s = 0; s < NSYM; s++) {
            if (!cnt[s]) continue;
            cnt[s]--;
            uint64_t m = multinom(cnt, C);
            if (idx < m) { out[i] = (unsigned char)s; break; }
            idx -= m; cnt[s]++;
        }
    }
}

__device__ static inline bool next_perm(unsigned char *a, int n) {
    int i = n - 2;
    while (i >= 0 && a[i] >= a[i + 1]) i--;
    if (i < 0) return false;
    int j = n - 1;
    while (a[j] <= a[i]) j--;
    unsigned char t = a[i]; a[i] = a[j]; a[j] = t;
    for (int l = i + 1, r = n - 1; l < r; l++, r--) { t = a[l]; a[l] = a[r]; a[r] = t; }
    return true;
}

// play; returns true if still running after cap cards
__device__ static bool play(const unsigned char *x) {
    unsigned char q0[64], q1[64];
    int h0 = 0, n0 = 0, h1 = 0, n1 = 0;
    for (int i = 0; i < dFl; i++) q0[n0++] = dFrame[i];
    for (int i = 0; i < dXl; i++) q0[n0++] = x[i];
    for (int i = 0; i < dSl; i++) q0[n0++] = dSfx[i];
    for (int i = 0; i < dOl; i++) q1[n1++] = dOth[i];
    int p = dStart; long long cards = 0;
    unsigned char pile[64];
    while (n0 && n1) {
        int np = 0, battle = 0, to_play = 1; unsigned char act = 0;
        while (to_play > 0) {
            unsigned char c;
            if (p == 0) { if (!n0) return false; c = q0[h0]; h0 = (h0 + 1) & 63; n0--; }
            else        { if (!n1) return false; c = q1[h1]; h1 = (h1 + 1) & 63; n1--; }
            pile[np++] = c; cards++;
            if (c == 0) { if (battle) { to_play--; if (to_play == 0 && act == 5) return false; } else p ^= 1; }
            else { battle = 1; to_play = pen(c); act = c; p ^= 1; }
        }
        p ^= 1;
        if (p == 0) for (int i = 0; i < np; i++) { q0[(h0 + n0) & 63] = pile[i]; n0++; }
        else        for (int i = 0; i < np; i++) { q1[(h1 + n1) & 63] = pile[i]; n1++; }
        if (cards >= dCap) return true;
    }
    return false;
}

__global__ void kern(uint64_t lo, uint64_t hi, unsigned long long *cand, unsigned int *ncand) {
    uint64_t t = (uint64_t)blockIdx.x * blockDim.x + threadIdx.x;
    uint64_t start = lo + t * PER_THREAD;
    if (start >= hi) return;
    uint64_t end = start + PER_THREAD; if (end > hi) end = hi;
    unsigned char x[MAXX];
    unrank(start, dCnt, dXl, x, dC);
    for (uint64_t i = start; i < end; i++) {
        if (play(x)) {
            unsigned int k = atomicAdd(ncand, 1u);
            if (k < MAXC) cand[k] = i;
        }
        if (i + 1 < end) next_perm(x, dXl);
    }
}

static int sym_of(char ch) { const char *S = "-JQKAW"; for (int s = 0; s < NSYM; s++) if (S[s] == ch) return s; fprintf(stderr, "bad card %c\n", ch); exit(1); }
#define CK(x) do { cudaError_t e = (x); if (e != cudaSuccess) { fprintf(stderr, "CUDA %s line %d\n", cudaGetErrorString(e), __LINE__); exit(2); } } while (0)

int main(int argc, char **argv) {
    if (argc != 13 && argc != 14) { fprintf(stderr, "usage: FRAME SUFFIX OTHER nBlank nJ nQ nK nA nW CAP NCHUNKS OUTPREFIX [START]\n"); return 1; }
    int start = argc == 14 ? atoi(argv[13]) : 0;
    for (int n = 0; n < 64; n++) { hC[n][0] = 1; for (int k = 1; k <= n; k++) hC[n][k] = hC[n - 1][k - 1] + (k <= n - 1 ? hC[n - 1][k] : 0); }
    const char *frame = argv[1], *suffix = argv[2], *other = argv[3];
    int cnt[NSYM]; for (int s = 0; s < NSYM; s++) cnt[s] = atoi(argv[4 + s]);
    long long cap = atoll(argv[10]); int nchunks = atoi(argv[11]); const char *pre = argv[12];
    int fl = strlen(frame), sl = strlen(suffix), ol = strlen(other), xl = 0;
    for (int s = 0; s < NSYM; s++) xl += cnt[s];
    if (fl + xl + sl > 63 || ol > 63 || xl > MAXX || sl > 64 || fl > 64) { fprintf(stderr, "too long\n"); return 1; }
    unsigned char f[64], sf[64], ot[64];
    for (int i = 0; i < fl; i++) f[i] = sym_of(frame[i]);
    for (int i = 0; i < sl; i++) sf[i] = sym_of(suffix[i]);
    for (int i = 0; i < ol; i++) ot[i] = sym_of(other[i]);
    CK(cudaMemcpyToSymbol(dC, hC, sizeof hC));
    CK(cudaMemcpyToSymbol(dFrame, f, 64)); CK(cudaMemcpyToSymbol(dSfx, sf, 64)); CK(cudaMemcpyToSymbol(dOth, ot, 64));
    CK(cudaMemcpyToSymbol(dFl, &fl, sizeof fl)); CK(cudaMemcpyToSymbol(dSl, &sl, sizeof sl)); CK(cudaMemcpyToSymbol(dOl, &ol, sizeof ol));
    CK(cudaMemcpyToSymbol(dXl, &xl, sizeof xl)); CK(cudaMemcpyToSymbol(dCnt, cnt, sizeof cnt)); CK(cudaMemcpyToSymbol(dCap, &cap, sizeof cap)); CK(cudaMemcpyToSymbol(dStart, &start, sizeof start));
    uint64_t total = multinom(cnt, hC);
    fprintf(stderr, "arrangements %llu, hand sizes %d/%d, %d chunks (GPU)\n", (unsigned long long)total, fl + xl + sl, ol, nchunks);
    unsigned long long *dCand; unsigned int *dN;
    CK(cudaMalloc(&dCand, MAXC * sizeof(unsigned long long))); CK(cudaMalloc(&dN, sizeof(unsigned int)));
    time_t t0 = time(NULL); int done_run = 0; long long cand_total = 0;
    for (int c = 0; c < nchunks; c++) {
        char path[512]; snprintf(path, sizeof path, "%s.%d.done", pre, c);
        if (access(path, F_OK) == 0) continue;
        uint64_t lo = total * (uint64_t)c / nchunks, hi = total * (uint64_t)(c + 1) / nchunks;
        std::vector<unsigned long long> found;
        // launches of at most ~2^31 arrangements each, so candidate buffer overflow can be detected and redone
        uint64_t step = (uint64_t)1 << 30;
        for (uint64_t a = lo; a < hi; ) {
            uint64_t b = a + step < hi ? a + step : hi;
            CK(cudaMemset(dN, 0, sizeof(unsigned int)));
            uint64_t threads = (b - a + PER_THREAD - 1) / PER_THREAD;
            int bs = 128; uint64_t blocks = (threads + bs - 1) / bs;
            kern<<<(unsigned)blocks, bs>>>(a, b, dCand, dN);
            CK(cudaGetLastError()); CK(cudaDeviceSynchronize());
            unsigned int n; CK(cudaMemcpy(&n, dN, sizeof n, cudaMemcpyDeviceToHost));
            if (n > MAXC) { step /= 8; if (step < PER_THREAD) { fprintf(stderr, "too many candidates\n"); return 3; } continue; }
            std::vector<unsigned long long> v(n);
            if (n) CK(cudaMemcpy(v.data(), dCand, n * sizeof(unsigned long long), cudaMemcpyDeviceToHost));
            found.insert(found.end(), v.begin(), v.end());
            a = b;
        }
        char cp[512]; snprintf(cp, sizeof cp, "%s.%d.cand", pre, c);
        FILE *out = fopen(cp, "w");
        for (unsigned long long idx : found) {
            unsigned char x[MAXX]; unrank(idx, cnt, xl, x, hC);
            char buf[MAXX + 1]; for (int k = 0; k < xl; k++) buf[k] = "-JQKAW"[x[k]]; buf[xl] = 0;
            fprintf(out, "%s\n", buf);
        }
        fclose(out);
        FILE *d = fopen(path, "w"); fprintf(d, "%zu\n", found.size()); fclose(d);
        cand_total += found.size(); done_run++;
        double el = difftime(time(NULL), t0);
        fprintf(stderr, "chunk %d done (%d this run), candidates %zu, %.0fs, ETA %.0fs\n", c, done_run, found.size(), el,
                el / done_run * (nchunks - c - 1));
    }
    fprintf(stderr, "finished, candidates this run %lld\n", cand_total);
    return 0;
}

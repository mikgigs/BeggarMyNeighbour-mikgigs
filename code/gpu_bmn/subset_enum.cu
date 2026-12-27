// Complete enumeration of equal deals for a pack with an arbitrary multiset of courts.
// Usage: subset_enum N COURTS CAP OUTFILE      e.g.  subset_enum 52 QQKKAA 30000 out.txt
// COURTS is the list of court cards (J=1, Q=2, K=3, A=4); the rest of the N cards are blanks.
// Every arrangement is played; a game passing CAP cards is written as a candidate (verify with verify.py).
// Prints: deals, finished games, candidates, longest finished game and one deal reaching it.
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <cstdint>
#include <vector>
#include <string>
#include <algorithm>

#define MAXN 52
#define MAXK 16
#define MAXPERM 4096

__constant__ unsigned long long cBin[MAXN + 1][MAXK + 1];

struct Out {
    unsigned long long finished, cand, longest, bestCombo, bestPerm;
};

__device__ int play(const uint8_t *deck, int n, int cap) {
    uint8_t h[2][64]; int hd[2] = {0, 0}, ln[2];
    int half = n / 2;
    for (int i = 0; i < half; i++) { h[0][i] = deck[i]; h[1][i] = deck[half + i]; }
    ln[0] = ln[1] = half;
    uint8_t pile[MAXN];
    int mover = 0, cards = 0;
    while (true) {
        int np = 0, owed = 1; bool pay = false;
        while (owed > 0) {
            if (ln[mover] == 0) return cards;                   // cannot play: game over
            uint8_t c = h[mover][hd[mover]]; hd[mover] = (hd[mover] + 1) & 63; ln[mover]--;
            pile[np++] = c; cards++;
            if (c) { owed = c; pay = true; mover ^= 1; }
            else if (pay) { owed--; }
            else { mover ^= 1; }
        }
        mover ^= 1;                                            // the court player wins and leads
        int t = (hd[mover] + ln[mover]) & 63;
        for (int i = 0; i < np; i++) { h[mover][t] = pile[i]; t = (t + 1) & 63; }
        ln[mover] += np;
        if (ln[0] == 0 || ln[1] == 0) return cards;
        if (cards > cap) return -1;
    }
}

__global__ void kern(unsigned long long base, unsigned long long count, int n, int k, int nperm, int cap,
                     Out *out, unsigned long long *candBuf, unsigned long long candMax, const uint8_t *__restrict__ cPerm) {
    unsigned long long idx = base + blockIdx.x * (unsigned long long)blockDim.x + threadIdx.x;
    if (idx >= base + count) return;
    // unrank combination (colex) -> court positions
    int pos[MAXK]; unsigned long long r = idx; int p = n;
    for (int i = k; i >= 1; i--) {
        p--;
        while (cBin[p][i] > r) p--;
        pos[i - 1] = p; r -= cBin[p][i];
    }
    uint8_t deck[MAXN];
    unsigned long long fin = 0, cand = 0; int best = -1, bestPerm = 0;
    for (int q = 0; q < nperm; q++) {
        for (int i = 0; i < n; i++) deck[i] = 0;
        for (int i = 0; i < k; i++) deck[pos[i]] = cPerm[q * MAXK + i];
        int c = play(deck, n, cap);
        if (c < 0) {
            unsigned long long s = atomicAdd(&out->cand, 1ULL);
            if (s < candMax) { candBuf[2 * s] = idx; candBuf[2 * s + 1] = q; }
            cand++;
        } else {
            fin++;
            if (c > best) { best = c; bestPerm = q; }
        }
    }
    atomicAdd(&out->finished, fin);
    if (best >= 0) {
        unsigned long long packed = ((unsigned long long)best << 40) | ((unsigned long long)bestPerm << 0);
        unsigned long long old = atomicMax(&out->longest, packed);
        if (packed > old) { out->bestCombo = idx; }   // racy but only used as an example deal
    }
}

int main(int argc, char **argv) {
    if (argc < 5) { fprintf(stderr, "usage: subset_enum N COURTS CAP OUT\n"); return 1; }
    int n = atoi(argv[1]); std::string courts = argv[2]; int cap = atoi(argv[3]);
    int k = courts.size();
    if (n % 2 || n > MAXN || k > MAXK || k > n) { fprintf(stderr, "bad sizes\n"); return 1; }
    std::vector<uint8_t> vals;
    for (char ch : courts) vals.push_back(ch == 'J' ? 1 : ch == 'Q' ? 2 : ch == 'K' ? 3 : 4);
    std::sort(vals.begin(), vals.end());
    std::vector<uint8_t> perms;
    do { perms.insert(perms.end(), vals.begin(), vals.end()); perms.resize(perms.size() + MAXK - k); }
    while (std::next_permutation(vals.begin(), vals.end()));
    int nperm = perms.size() / MAXK;
    if (nperm > MAXPERM) { fprintf(stderr, "too many orders %d\n", nperm); return 1; }
    static unsigned long long bin[MAXN + 1][MAXK + 1];
    for (int a = 0; a <= MAXN; a++) for (int b = 0; b <= MAXK; b++)
        bin[a][b] = b == 0 ? 1 : a == 0 ? 0 : bin[a - 1][b - 1] + bin[a - 1][b];
    cudaMemcpyToSymbol(cBin, bin, sizeof(bin));
    uint8_t *dPerm; cudaMalloc(&dPerm, perms.size()); cudaMemcpy(dPerm, perms.data(), perms.size(), cudaMemcpyHostToDevice);
    unsigned long long ncomb = bin[n][k];
    Out *dOut; cudaMalloc(&dOut, sizeof(Out)); cudaMemset(dOut, 0, sizeof(Out));
    const unsigned long long candMax = 1 << 22;
    unsigned long long *dCand; cudaMalloc(&dCand, candMax * 2 * 8);
    unsigned long long chunk = 1ULL << 22;
    if (nperm > 100) chunk = 1ULL << 18;
    for (unsigned long long b = 0; b < ncomb; b += chunk) {
        unsigned long long cnt = std::min(chunk, ncomb - b);
        kern<<<(cnt + 127) / 128, 128>>>(b, cnt, n, k, nperm, cap, dOut, dCand, candMax, dPerm);
        cudaError_t e = cudaDeviceSynchronize();
        if (e != cudaSuccess) { fprintf(stderr, "cuda error %s\n", cudaGetErrorString(e)); return 2; }
    }
    Out o; cudaMemcpy(&o, dOut, sizeof(Out), cudaMemcpyDeviceToHost);
    unsigned long long nc = std::min(o.cand, candMax);
    std::vector<unsigned long long> cand(nc * 2);
    cudaMemcpy(cand.data(), dCand, nc * 16, cudaMemcpyDeviceToHost);
    auto deckStr = [&](unsigned long long ci, int q) {
        int pos[MAXK]; unsigned long long r = ci; int p = n;
        for (int i = k; i >= 1; i--) { p--; while (bin[p][i] > r) p--; pos[i - 1] = p; r -= bin[p][i]; }
        std::string s(n, '-');
        for (int i = 0; i < k; i++) s[pos[i]] = " JQKA"[perms[q * MAXK + i]];
        return s.substr(0, n / 2) + "/" + s.substr(n / 2);
    };
    FILE *f = fopen(argv[4], "w");
    for (unsigned long long i = 0; i < nc; i++) fprintf(f, "%s\n", deckStr(cand[2 * i], (int)cand[2 * i + 1]).c_str());
    fclose(f);
    unsigned long long total = ncomb * nperm;
    int longest = (int)(o.longest >> 40); int bp = (int)(o.longest & 0xffffffffffULL);
    printf("n=%d courts=%s deals=%llu finished=%llu candidates=%llu%s longest=%d example=%s\n", n, courts.c_str(), total,
           o.finished, o.cand, o.cand > candMax ? "(TRUNCATED)" : "", longest, deckStr(o.bestCombo, bp).c_str());
    if (o.finished + o.cand != total) printf("COUNT MISMATCH\n");
    return 0;
}

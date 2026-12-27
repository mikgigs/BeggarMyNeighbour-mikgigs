// Complete enumeration of equal deals for a pack with an arbitrary multiset of courts; subset_enum.cu with one deal per GPU
// thread instead of one layout per thread, so packs with many court orders (34,650 for four each of three ranks) keep the
// threads busy and each GPU call stays short.
// Usage: subset_enum2 N COURTS CAP OUTFILE [START COUNT]      e.g.  subset_enum2 22 JJJJQQQQKKKK 20000 out.txt
// START COUNT (2026-11-11) play only the deals with index START to START+COUNT-1, so a search runs in resumable chunks.
// COURTS is the list of court cards (J=1, Q=2, K=3, A=4); the rest of the N cards are blanks.
// Every arrangement is played; a game passing CAP cards is written as a candidate (verify with plan/reduced_check.py).
// Prints: deals, finished games, candidates, longest finished game and one deal reaching it.
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <cstdint>
#include <vector>
#include <string>
#include <algorithm>
#include <ctime>

#define MAXN 52
#define MAXK 16
#define MAXPERM 65536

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
    unsigned long long combo = idx / nperm; int q = (int)(idx % nperm);
    // unrank combination (colex) -> court positions
    int pos[MAXK]; unsigned long long r = combo; int p = n;
    for (int i = k; i >= 1; i--) {
        p--;
        while (cBin[p][i] > r) p--;
        pos[i - 1] = p; r -= cBin[p][i];
    }
    uint8_t deck[MAXN];
    for (int i = 0; i < n; i++) deck[i] = 0;
    for (int i = 0; i < k; i++) deck[pos[i]] = cPerm[q * MAXK + i];
    int c = play(deck, n, cap);
    if (c < 0) {
        unsigned long long s = atomicAdd(&out->cand, 1ULL);
        if (s < candMax) { candBuf[2 * s] = combo; candBuf[2 * s + 1] = q; }
    } else {
        atomicAdd(&out->finished, 1ULL);
        unsigned long long packed = ((unsigned long long)c << 40) | (unsigned long long)q;
        unsigned long long old = atomicMax(&out->longest, packed);
        if (packed > old) { out->bestCombo = combo; }   // racy but only used as an example deal
    }
}

int main(int argc, char **argv) {
    if (argc < 5) { fprintf(stderr, "usage: subset_enum2 N COURTS CAP OUT\n"); return 1; }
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
    unsigned long long all = ncomb * nperm;
    unsigned long long first = argc >= 7 ? strtoull(argv[5], nullptr, 10) : 0;
    unsigned long long last = argc >= 7 ? std::min(all, first + strtoull(argv[6], nullptr, 10)) : all;
    if (first > last) first = last;
    unsigned long long total = last - first;
    const unsigned long long chunk = 1ULL << 26;
    time_t t0 = time(0), tLast = 0;
    for (unsigned long long b = first; b < last; b += chunk) {
        unsigned long long cnt = std::min(chunk, last - b);
        kern<<<(cnt + 127) / 128, 128>>>(b, cnt, n, k, nperm, cap, dOut, dCand, candMax, dPerm);
        cudaError_t e = cudaDeviceSynchronize();
        if (e != cudaSuccess) { fprintf(stderr, "cuda error %s\n", cudaGetErrorString(e)); return 2; }
        time_t now = time(0);
        if (now - tLast >= 10 || b + cnt >= last) {     // live progress, one line in OUT.progress
            tLast = now; double el = difftime(now, t0); el = el > 0 ? el : 1;
            Out p; cudaMemcpy(&p, dOut, sizeof(Out), cudaMemcpyDeviceToHost);
            double done = (double)(b + cnt - first);
            FILE *g = fopen((std::string(argv[4]) + ".progress").c_str(), "w");
            if (g) { fprintf(g, "%.2f%% of %.4g deals, %.3g deals/s, candidates %llu, elapsed %.0f s, remaining about %.2f h\n", 100.0 * done / total, (double)total,
                             done / el, p.cand, el, (total - done) / (done / el) / 3600); fclose(g); }
        }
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
    int longest = (int)(o.longest >> 40); int bp = (int)(o.longest & 0xffffffffffULL);
    printf("n=%d courts=%s deals=%llu finished=%llu candidates=%llu%s longest=%d example=%s range=[%llu,%llu) of %llu\n", n, courts.c_str(), total,
           o.finished, o.cand, o.cand > candMax ? "(TRUNCATED)" : "", longest, deckStr(o.bestCombo, bp).c_str(), first, last, all);
    if (o.finished + o.cand != total) printf("COUNT MISMATCH\n");
    return 0;
}

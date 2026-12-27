// Complete search for cycles whose smallest hand (between tricks) has exactly m cards, for a given small hand S.
// At that moment the big hand has just won a trick, so it leads and ends with its pile tail C + p(C) blanks (tail lemma).
// Enumerates every big hand = body + tail, with the remaining courts in every order, plays from (big leads),
// drops a branch as soon as a hand has fewer than m cards between tricks, and reports positions that return to themselves.
// v3 (2026-11-07): also counts cards played (cards/s, mean cards per game) and shows the rate of the last 16 chunks.
// v2: progress line per chunk to OUT.progress, hits written after every chunk, START_CHUNK and MAX_CHUNKS (0 = all) to resume or benchmark.
// Usage: minhand_enum2 N PACK_COURTS SMALL TAIL CAP OUT [START_CHUNK MAX_CHUNKS]     e.g. minhand_enum 42 JJJQQQKKKAAA Q-- A---- 4000 out.txt
#include <cstdio>
#include <cstdlib>
#include <cstdint>
#include <vector>
#include <string>
#include <algorithm>
#include <ctime>

#define MAXN 52
#define MAXK 16
__constant__ unsigned long long cBin[MAXN + 1][MAXK + 1];

struct Out { unsigned long long done, loops, capped, pruned, cards; };

__device__ int run(const uint8_t *big, int nb, const uint8_t *small, int ns, int m, int cap, int &cards) {
    // returns 1 = returns to start, 2 = cap, 0 = finite or pruned
    uint8_t h[2][64]; int hd[2] = {0, 0}, ln[2] = {nb, ns};
    for (int i = 0; i < nb; i++) h[0][i] = big[i];
    for (int i = 0; i < ns; i++) h[1][i] = small[i];
    uint8_t pile[MAXN];
    int mover = 0; cards = 0;
    while (true) {
        int np = 0, owed = 1; bool pay = false;
        while (owed > 0) {
            if (ln[mover] == 0) return 0;
            uint8_t c = h[mover][hd[mover]]; hd[mover] = (hd[mover] + 1) & 63; ln[mover]--;
            pile[np++] = c; cards++;
            if (c) { owed = c; pay = true; mover ^= 1; }
            else if (pay) owed--;
            else mover ^= 1;
        }
        mover ^= 1;
        int t = (hd[mover] + ln[mover]) & 63;
        for (int i = 0; i < np; i++) { h[mover][t] = pile[i]; t = (t + 1) & 63; }
        ln[mover] += np;
        if (ln[0] < m || ln[1] < m) return 0;
        if (mover == 0 && ln[0] == nb && ln[1] == ns) {
            bool same = true;
            for (int i = 0; i < ns && same; i++) same = h[1][(hd[1] + i) & 63] == small[i];
            for (int i = 0; i < nb && same; i++) same = h[0][(hd[0] + i) & 63] == big[i];
            if (same) return 1;
        }
        if (cards > cap) return 2;
    }
}

__global__ void kern(unsigned long long base, unsigned long long count, int L, int k, unsigned long long nperm,
                     const uint8_t *__restrict__ perms, const uint8_t *tail, int nt, const uint8_t *small, int ns,
                     int m, int cap, Out *out, unsigned long long *buf, unsigned long long bufMax) {
    unsigned long long idx = base + blockIdx.x * (unsigned long long)blockDim.x + threadIdx.x;
    bool act = idx < base + count;
    int cards = 0, res = 0;
    if (act) {
        unsigned long long ci = idx / nperm, q = idx % nperm;
        uint8_t big[MAXN];
        for (int i = 0; i < L; i++) big[i] = 0;
        unsigned long long r = ci; int p = L;
        for (int i = k; i >= 1; i--) { p--; while (cBin[p][i] > r) p--; big[p] = perms[q * MAXK + i - 1]; r -= cBin[p][i]; }
        for (int i = 0; i < nt; i++) big[L + i] = tail[i];
        uint8_t sm[8]; for (int i = 0; i < ns; i++) sm[i] = small[i];
        res = run(big, L + nt, sm, ns, m, cap, cards);
        if (res) {
            unsigned long long s = atomicAdd(&out->loops, 1ULL);
            if (s < bufMax) buf[s] = idx * 2 + (res == 2);
        }
    }
    unsigned int w = __reduce_add_sync(0xffffffffu, (unsigned int)cards);
    if ((threadIdx.x & 31) == 0) atomicAdd(&out->cards, (unsigned long long)w);
}

static uint8_t val(char c) { return c == 'J' ? 1 : c == 'Q' ? 2 : c == 'K' ? 3 : c == 'A' ? 4 : 0; }

int main(int argc, char **argv) {
    if (argc < 7) { fprintf(stderr, "usage: minhand_enum N PACK_COURTS SMALL TAIL CAP OUT\n"); return 1; }
    int n = atoi(argv[1]); std::string pack = argv[2], S = argv[3], T = argv[4]; int cap = atoi(argv[5]);
    int cnt[5] = {0};
    for (char c : pack) cnt[val(c)]++;
    for (char c : S) if (val(c)) cnt[val(c)]--;
    for (char c : T) if (val(c)) cnt[val(c)]--;
    for (int r = 1; r <= 4; r++) if (cnt[r] < 0) { printf("impossible\n"); return 0; }
    int ns = S.size(), nt = T.size(), L = n - ns - nt;
    std::vector<uint8_t> rest;
    for (int r = 1; r <= 4; r++) for (int i = 0; i < cnt[r]; i++) rest.push_back(r);
    int k = rest.size();
    if (k > L || k > MAXK) { printf("impossible\n"); return 0; }
    std::vector<uint8_t> perms;
    do { perms.insert(perms.end(), rest.begin(), rest.end()); perms.resize(perms.size() + MAXK - k); }
    while (std::next_permutation(rest.begin(), rest.end()));
    unsigned long long nperm = perms.size() / MAXK;
    static unsigned long long bin[MAXN + 1][MAXK + 1];
    for (int a = 0; a <= MAXN; a++) for (int b = 0; b <= MAXK; b++)
        bin[a][b] = b == 0 ? 1 : a == 0 ? 0 : bin[a - 1][b - 1] + bin[a - 1][b];
    cudaMemcpyToSymbol(cBin, bin, sizeof(bin));
    uint8_t *dPerm, *dTail, *dSmall;
    cudaMalloc(&dPerm, perms.size()); cudaMemcpy(dPerm, perms.data(), perms.size(), cudaMemcpyHostToDevice);
    std::vector<uint8_t> tv, sv; for (char c : T) tv.push_back(val(c)); for (char c : S) sv.push_back(val(c));
    cudaMalloc(&dTail, 8); cudaMemcpy(dTail, tv.data(), nt, cudaMemcpyHostToDevice);
    cudaMalloc(&dSmall, 8); cudaMemcpy(dSmall, sv.data(), ns, cudaMemcpyHostToDevice);
    Out *dOut; cudaMalloc(&dOut, sizeof(Out)); cudaMemset(dOut, 0, sizeof(Out));
    const unsigned long long bufMax = 1 << 24;
    unsigned long long *dBuf; cudaMalloc(&dBuf, bufMax * 8);
    unsigned long long total = bin[L][k] * nperm, chunk = 1ULL << 26;
    fprintf(stderr, "n=%d small=%s tail=%s body=%d courts=%d orders=%llu positions=%.4g\n", n, S.c_str(), T.c_str(), L, k, nperm, (double)total);
    unsigned long long startChunk = argc > 7 ? strtoull(argv[7], 0, 10) : 0, maxChunks = argc > 8 ? strtoull(argv[8], 0, 10) : 0;
    unsigned long long nChunks = (total + chunk - 1) / chunk, written = 0;
    std::string prog = std::string(argv[6]) + ".progress";
    FILE *f = fopen(argv[6], startChunk ? "a" : "w");
    time_t t0 = time(0), tl = t0; unsigned long long chl = startChunk;
    auto deck = [&](unsigned long long code) {
        unsigned long long idx = code / 2, ci = idx / nperm, q = idx % nperm;
        std::string big(L, '-'); unsigned long long r = ci; int p = L;
        for (int j = k; j >= 1; j--) { p--; while (bin[p][j] > r) p--; big[p] = " JQKA"[perms[q * MAXK + j - 1]]; r -= bin[p][j]; }
        return big + T + "/" + S + (code & 1 ? " cap" : " loop");
    };
    for (unsigned long long ch = startChunk; ch < nChunks && (!maxChunks || ch < startChunk + maxChunks); ch++) {
        unsigned long long b = ch * chunk, c = std::min(chunk, total - b);
        kern<<<(c + 255) / 256, 256>>>(b, c, L, k, nperm, dPerm, dTail, nt, dSmall, ns, ns, cap, dOut, dBuf, bufMax);
        cudaError_t e = cudaDeviceSynchronize();
        if (e != cudaSuccess) { fprintf(stderr, "cuda %s\n", cudaGetErrorString(e)); return 2; }
        Out o; cudaMemcpy(&o, dOut, sizeof(Out), cudaMemcpyDeviceToHost);
        unsigned long long nl = std::min(o.loops, bufMax);
        if (nl > written) {
            std::vector<unsigned long long> buf(nl - written);
            cudaMemcpy(buf.data(), dBuf + written, (nl - written) * 8, cudaMemcpyDeviceToHost);
            for (auto v : buf) fprintf(f, "%s\n", deck(v).c_str());
            fflush(f); written = nl;
        }
        if (ch % 16 == 0 || ch + 1 == nChunks) {
            time_t now = time(0); double el = difftime(now, t0), done = (double)(ch + 1 - startChunk) * chunk;
            double avg = done / (el > 0 ? el : 1), dl = difftime(now, tl);
            double recent = dl > 0 ? (double)(ch + 1 - chl) * chunk / dl : avg;
            if (dl >= 30) { tl = now; chl = ch + 1; }
            double games = (double)std::min(total, (ch + 1) * chunk) - (double)startChunk * chunk;
            FILE *g = fopen(prog.c_str(), "w");
            fprintf(g, "chunk %llu of %llu (%.2f%%), positions/s %.3g (average %.3g), cards/s %.3g, mean %.1f cards per game, hits %llu, elapsed %.0f s, remaining about %.1f h\n",
                    ch + 1, nChunks, 100.0 * (ch + 1) / nChunks, recent, avg, o.cards / (el > 0 ? el : 1), o.cards / games, o.loops, el,
                    (double)(nChunks - ch - 1) * chunk / recent / 3600);
            fclose(g);
        }
    }
    fclose(f);
    Out o; cudaMemcpy(&o, dOut, sizeof(Out), cudaMemcpyDeviceToHost);
    printf("n=%d small=%s tail=%s positions=%llu hits=%llu%s\n", n, S.c_str(), T.c_str(), total, o.loops, o.loops > bufMax ? " TRUNCATED" : "");
    return 0;
}

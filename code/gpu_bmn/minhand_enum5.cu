// v5 (2026-11-08): as v4, but every GPU thread plays K positions back to back (strided), so lanes do not idle while the
// longest game of their warp finishes (lane utilisation ~25% -> ~80% expected). Usage adds K (default 64) at the end.
// v4 (2026-11-08): minimal-hand search with two PROVED reductions (linux/LEMMAS.md):
//  Lemma 5: only big hands that start with a LIVE prefix are enumerated (prefix file from gen_prefixes.py);
//  Lemma 6: a game stops at the first junction (small hand exactly m cards) that is smaller than the start in a fixed
//           order (small hand, then big hand, cards ordered - J Q K A); that cycle is found from its smallest junction.
// So each cycle is reported once, from its smallest junction. Everything else is as in v2: start = big hand leads,
// small hand S, big hand = prefix + rest of body + tail T; drop a game when a hand has < m cards between tricks.
// Progress (every ~5 s) in OUT.progress: % of live positions, games/s, cards/s, mean cards per game, hits, ETA.
// Hits saved after every chunk. Resume: START_CHUNK. Usage: minhand_enum4 PREFIXFILE CAP OUT [START_CHUNK MAX_CHUNKS]
#include <cstdio>
#include <cstdlib>
#include <cstdint>
#include <vector>
#include <string>
#include <algorithm>
#include <ctime>
#include <fstream>
#include <sstream>

#define MAXN 52
#define MAXP 16
struct Pre { uint8_t len; uint8_t cards[MAXP]; uint8_t cnt[5]; };
struct Out { unsigned long long loops, cards, games; };

static uint8_t val(char c) { return c == 'J' ? 1 : c == 'Q' ? 2 : c == 'K' ? 3 : c == 'A' ? 4 : 0; }

__device__ int run(const uint8_t *big, int nb, const uint8_t *small, int ns, int cap, int &cards) {
    // 1 = returns to the start (up to the players' names), 2 = cap, 3 = smaller junction, 0 = ends or hand < m
    uint8_t h[2][64]; int hd[2] = {0, 0}, ln[2] = {nb, ns};
    for (int i = 0; i < nb; i++) h[0][i] = big[i];
    for (int i = 0; i < ns; i++) h[1][i] = small[i];
    uint8_t pile[MAXN]; int mover = 0, m = ns; cards = 0;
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
        int lo = ln[0] < ln[1] ? ln[0] : ln[1];
        if (lo < m) return 0;
        if (lo == m) {
            int sp = ln[0] == m ? 0 : 1, bp = sp ^ 1, cmp = 0;
            for (int i = 0; i < ns && !cmp; i++) { int a = h[sp][(hd[sp] + i) & 63], b = small[i]; cmp = (a > b) - (a < b); }
            for (int i = 0; i < nb && !cmp; i++) { int a = h[bp][(hd[bp] + i) & 63], b = big[i]; cmp = (a > b) - (a < b); }
            if (cmp == 0) return 1;
            if (cmp < 0) return 3;
        }
        if (cards > cap) return 2;
    }
}

__global__ void kern(unsigned long long base, unsigned long long count, const unsigned long long *__restrict__ off, int np,
                     const Pre *__restrict__ pre, const unsigned long long *__restrict__ psize, int L, const uint8_t *tail, int nt,
                     const uint8_t *small, int ns, int cap, Out *out, unsigned long long *buf, unsigned long long bufMax, int K) {
    unsigned long long nth = (count + K - 1) / K;
    unsigned long long tid = blockIdx.x * (unsigned long long)blockDim.x + threadIdx.x;
    unsigned long long myCards = 0, myGames = 0;
    if (tid < nth) {
        for (int k = 0; k < K; k++) {
            unsigned long long idx = base + tid + (unsigned long long)k * nth;
            if (idx >= base + count) break;
            int lo = 0, hi = np;
            while (hi - lo > 1) { int mid = (lo + hi) >> 1; if (off[mid] <= idx) lo = mid; else hi = mid; }
            unsigned long long r = idx - off[lo], M = psize[lo];
            Pre p = pre[lo];
            uint8_t big[MAXN]; int c[5];
            for (int i = 0; i < p.len; i++) big[i] = p.cards[i];
            for (int s = 0; s < 5; s++) c[s] = p.cnt[s];
            int n = L - p.len;
            for (int pos = p.len; pos < L; pos++, n--) {
                for (int s = 0; s < 5; s++) {
                    if (!c[s]) continue;
                    unsigned long long sub = M * c[s] / n;
                    if (r < sub) { big[pos] = s; c[s]--; M = sub; break; }
                    r -= sub;
                }
            }
            for (int i = 0; i < nt; i++) big[L + i] = tail[i];
            uint8_t sm[8]; for (int i = 0; i < ns; i++) sm[i] = small[i];
            int cards = 0;
            int res = run(big, L + nt, sm, ns, cap, cards);
            myCards += cards; myGames++;
            if (res == 1 || res == 2) {
                unsigned long long s = atomicAdd(&out->loops, 1ULL);
                if (s < bufMax) buf[s] = idx * 2 + (res == 2);
            }
        }
    }
    atomicAdd(&out->cards, myCards); atomicAdd(&out->games, myGames);
}

static unsigned long long multinom(int n, const int *c) {   // exact, n <= 52
    unsigned long long M = 1; int rem = n;
    int cc[5]; for (int s = 0; s < 5; s++) cc[s] = c[s];
    // build up: M(n; c) = prod over symbols of C(rem, c_s)
    for (int s = 0; s < 5; s++) {
        unsigned long long b = 1;
        for (int i = 1; i <= cc[s]; i++) b = b * (rem - cc[s] + i) / i;
        M *= b; rem -= cc[s];
    }
    return M;
}

int main(int argc, char **argv) {
    if (argc < 4) { fprintf(stderr, "usage: minhand_enum5 PREFIXFILE CAP OUT [START_CHUNK MAX_CHUNKS K]\n"); return 1; }
    std::ifstream in(argv[1]); std::string line; std::getline(in, line);
    std::istringstream hs(line); int N, L, D; std::string pack, S, T; hs >> N >> pack >> S >> T >> L >> D;
    int cap = atoi(argv[2]);
    int cnt0[5] = {0, 0, 0, 0, 0};
    for (char ch : pack) cnt0[val(ch)]++;
    for (char ch : S + T) if (val(ch)) cnt0[val(ch)]--;
    cnt0[0] = L; for (int s = 1; s < 5; s++) cnt0[0] -= cnt0[s];
    std::vector<Pre> pre; std::vector<unsigned long long> off(1, 0), psize; std::vector<std::string> pstr;
    while (std::getline(in, line)) {
        if (line.empty()) continue;
        Pre p; p.len = line.size(); int c[5]; for (int s = 0; s < 5; s++) c[s] = cnt0[s];
        for (int i = 0; i < p.len; i++) { p.cards[i] = val(line[i]); c[p.cards[i]]--; }
        for (int s = 0; s < 5; s++) p.cnt[s] = c[s];
        unsigned long long sz = multinom(L - p.len, c);
        pre.push_back(p); psize.push_back(sz); off.push_back(off.back() + sz); pstr.push_back(line);
    }
    int np = pre.size(); unsigned long long total = off.back();
    unsigned long long full = multinom(L, cnt0);
    int ns = S.size(), nt = T.size();
    std::vector<uint8_t> tv, sv; for (char c : T) tv.push_back(val(c)); for (char c : S) sv.push_back(val(c));
    Pre *dPre; unsigned long long *dOff, *dSize; uint8_t *dTail, *dSmall;
    cudaMalloc(&dPre, np * sizeof(Pre)); cudaMemcpy(dPre, pre.data(), np * sizeof(Pre), cudaMemcpyHostToDevice);
    cudaMalloc(&dOff, (np + 1) * 8); cudaMemcpy(dOff, off.data(), (np + 1) * 8, cudaMemcpyHostToDevice);
    cudaMalloc(&dSize, np * 8); cudaMemcpy(dSize, psize.data(), np * 8, cudaMemcpyHostToDevice);
    cudaMalloc(&dTail, 8); cudaMemcpy(dTail, tv.data(), nt, cudaMemcpyHostToDevice);
    cudaMalloc(&dSmall, 8); cudaMemcpy(dSmall, sv.data(), ns, cudaMemcpyHostToDevice);
    Out *dOut; cudaMalloc(&dOut, sizeof(Out)); cudaMemset(dOut, 0, sizeof(Out));
    const unsigned long long bufMax = 1 << 22; unsigned long long *dBuf; cudaMalloc(&dBuf, bufMax * 8);
    const unsigned long long chunk = 1ULL << 26; unsigned long long nChunks = (total + chunk - 1) / chunk;
    unsigned long long startChunk = argc > 4 ? strtoull(argv[4], 0, 10) : 0, maxChunks = argc > 5 ? strtoull(argv[5], 0, 10) : 0;
    int K = argc > 6 ? atoi(argv[6]) : 64;
    fprintf(stderr, "N=%d S=%s T=%s: full part %.4g positions, %d live prefixes (depth %d) -> %.4g positions (%.1f%% pruned), %llu chunks\n",
            N, S.c_str(), T.c_str(), (double)full, np, D, (double)total, 100.0 * (1 - (double)total / full), nChunks);
    auto deck = [&](unsigned long long code) {
        unsigned long long idx = code / 2;
        int lo = std::upper_bound(off.begin(), off.end(), idx) - off.begin() - 1;
        unsigned long long r = idx - off[lo], M = psize[lo]; std::string big = pstr[lo];
        int c[5]; for (int s = 0; s < 5; s++) c[s] = pre[lo].cnt[s];
        for (int n = L - pre[lo].len; n > 0; n--)
            for (int s = 0; s < 5; s++) {
                if (!c[s]) continue;
                unsigned long long sub = M * c[s] / n;
                if (r < sub) { big += "-JQKA"[s]; c[s]--; M = sub; break; }
                r -= sub;
            }
        return big + T + "/" + S + (code & 1 ? " cap" : " loop");
    };
    std::string prog = std::string(argv[3]) + ".progress";
    FILE *f = fopen(argv[3], startChunk ? "a" : "w");
    time_t t0 = time(0), tl = 0; unsigned long long written = 0;
    for (unsigned long long ch = startChunk; ch < nChunks && (!maxChunks || ch < startChunk + maxChunks); ch++) {
        unsigned long long b = ch * chunk, c = std::min(chunk, total - b);
        unsigned long long nth = (c + K - 1) / K;
        kern<<<(nth + 255) / 256, 256>>>(b, c, dOff, np, dPre, dSize, L, dTail, nt, dSmall, ns, cap, dOut, dBuf, bufMax, K);
        cudaError_t e = cudaDeviceSynchronize();
        if (e != cudaSuccess) { fprintf(stderr, "cuda %s\n", cudaGetErrorString(e)); return 2; }
        Out o; cudaMemcpy(&o, dOut, sizeof(Out), cudaMemcpyDeviceToHost);
        unsigned long long nl = std::min(o.loops, bufMax);
        if (nl > written) {
            std::vector<unsigned long long> bb(nl - written);
            cudaMemcpy(bb.data(), dBuf + written, (nl - written) * 8, cudaMemcpyDeviceToHost);
            for (auto v : bb) fprintf(f, "%s\n", deck(v).c_str());
            fflush(f); written = nl;
        }
        time_t now = time(0);
        if (now - tl >= 5 || ch + 1 == nChunks) {
            tl = now; double el = difftime(now, t0); el = el > 0 ? el : 1;
            FILE *g = fopen(prog.c_str(), "w");
            fprintf(g, "chunk %llu of %llu (%.2f%%), games %.4g of %.4g live (%.1f%% of the part pruned), games/s %.3g, cards/s %.3g, "
                       "mean %.1f cards per game, hits %llu, elapsed %.0f s, remaining about %.2f h\n",
                    ch + 1, nChunks, 100.0 * (ch + 1) / nChunks, (double)o.games, (double)total, 100.0 * (1 - (double)total / full),
                    o.games / el, o.cards / el, o.cards / (double)(o.games ? o.games : 1), o.loops, el,
                    (double)(nChunks - ch - 1) * chunk / (o.games / el) / 3600);
            fclose(g);
        }
    }
    fclose(f);
    Out o; cudaMemcpy(&o, dOut, sizeof(Out), cudaMemcpyDeviceToHost);
    printf("N=%d small=%s tail=%s full=%.4g live=%.4g games=%llu hits=%llu\n", N, S.c_str(), T.c_str(), (double)full, (double)total, o.games, o.loops);
    return 0;
}

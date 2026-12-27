// Exhaustive GPU search for non-terminating Beggar-My-Neighbour games on small decks.
//
// A deck has `courts` copies each of J, Q, K, A plus (size - 4*courts) blanks. Every distinct
// arrangement (multiset permutation, in lexicographic order) is given an index; each GPU thread
// unranks the first index of its block and then steps with next_permutation. Player 1 gets the
// first size/2 cards and leads. Rules match the reference Python implementation: the game ends
// when the player to move has no cards, or when the loser of a trick has none left after it.
//
// Plain branching play per thread. Measured faster than the acinnes/bmn lookup-table design with
// shared-memory batches once that design really plays all its batches (65M vs 25M deals/s on
// courts=3, size 52).
//
// Games reaching --cap turns are logged; the host then plays each one with exact cycle detection
// (repeated trick-boundary state) and writes the confirmed infinite ones to --output.
//
// Usage: bmn_small --size 24 --courts 4 [--start I] [--count N] [--cap 20000] [--output FILE]

#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <cstdint>
#include <chrono>
#include <string>
#include <set>
#include <deque>
#include <vector>

#define CUDA_CHECK(call) do { \
    cudaError_t err_ = (call); \
    if (err_ != cudaSuccess) { \
        fprintf(stderr, "CUDA error %s at %s:%d: %s\n", #call, __FILE__, __LINE__, cudaGetErrorString(err_)); \
        exit(1); \
    } \
} while (0)

#define MAX_SIZE 52             // project rule: decks never exceed 52 cards
#define HAND_CAP 64             // power of two, >= MAX_SIZE
#define NUM_TYPES 5             // 0 = blank, 1 = J, 2 = Q, 3 = K, 4 = A (value = penalty)
#define THREADS 256
#define PER_THREAD 1024
#define LOG_CAPACITY (1 << 16)

typedef unsigned long long u64;

struct Candidate {
    u64 index;
    unsigned turns;
};

__device__ unsigned d_log_count;
__device__ Candidate d_log[LOG_CAPACITY];
__device__ u64 d_best;          // (turns << 46) | index of the longest finite game

// Number of distinct arrangements of a multiset with the given type counts. Each step keeps r
// an exact integer (r * n / k is the binomial recurrence), so this is exact while total < 2^57.
__host__ __device__ u64 multinomial(const int cnt[NUM_TYPES]) {
    u64 r = 1;
    int n = 0;
    for (int t = 0; t < NUM_TYPES; t++) {
        for (int k = 1; k <= cnt[t]; k++) {
            n++;
            r = r * n / k;
        }
    }
    return r;
}

// Arrangement number `index` (lexicographic, types ordered 0..4).
__host__ __device__ void unrank(u64 index, int size, const int counts[NUM_TYPES], uint8_t *deck) {
    int cnt[NUM_TYPES];
    for (int t = 0; t < NUM_TYPES; t++) cnt[t] = counts[t];
    u64 total = multinomial(cnt);
    for (int pos = 0; pos < size; pos++) {
        int rem = size - pos;
        for (int t = 0; t < NUM_TYPES; t++) {
            if (cnt[t] == 0) continue;
            u64 with_t = total * cnt[t] / rem;
            if (index < with_t) {
                deck[pos] = (uint8_t)t;
                cnt[t]--;
                total = with_t;
                break;
            }
            index -= with_t;
        }
    }
}

__device__ bool next_permutation(uint8_t *a, int n) {
    int i = n - 2;
    while (i >= 0 && a[i] >= a[i + 1]) i--;
    if (i < 0) return false;
    int j = n - 1;
    while (a[j] <= a[i]) j--;
    uint8_t t = a[i]; a[i] = a[j]; a[j] = t;
    for (int l = i + 1, r = n - 1; l < r; l++, r--) {
        t = a[l]; a[l] = a[r]; a[r] = t;
    }
    return true;
}

// Returns the number of turns; *capped is set if the game reached `cap` turns.
__device__ unsigned play(const uint8_t *deck, int size, unsigned cap, bool *capped) {
    uint8_t hand[2][HAND_CAP];
    uint8_t pile[HAND_CAP];
    unsigned head[2] = {0, 0}, tail[2];
    int half = size / 2;
    for (int i = 0; i < half; i++) {
        hand[0][i] = deck[i];
        hand[1][i] = deck[half + i];
    }
    tail[0] = tail[1] = half;
    unsigned np = 0, turns = 0;
    int cur = 0, pen = 0;
    *capped = false;
    while (true) {
        if (head[cur] == tail[cur])
            return turns;
        uint8_t c = hand[cur][head[cur]++ & (HAND_CAP - 1)];
        pile[np++] = c;
        turns++;
        if (c == 0) {
            if (pen == 0) {
                cur ^= 1;
            } else if (pen == 1) {
                // The player who laid the court card takes the pile and leads.
                cur ^= 1;
                for (unsigned i = 0; i < np; i++)
                    hand[cur][tail[cur]++ & (HAND_CAP - 1)] = pile[i];
                np = 0;
                pen = 0;
                if (head[cur ^ 1] == tail[cur ^ 1])
                    return turns;
                if (turns >= cap) {
                    *capped = true;
                    return turns;
                }
            } else {
                pen--;
            }
        } else {
            pen = c;
            cur ^= 1;
        }
    }
}

__global__ void search(u64 start, u64 end, int size, int c0, int c1, int c2, int c3, int c4, unsigned cap) {
    const int counts[NUM_TYPES] = {c0, c1, c2, c3, c4};
    u64 tid = (u64)blockIdx.x * blockDim.x + threadIdx.x;
    u64 idx = start + tid * PER_THREAD;
    if (idx >= end) return;
    u64 stop = idx + PER_THREAD < end ? idx + PER_THREAD : end;
    uint8_t deck[MAX_SIZE];
    unrank(idx, size, counts, deck);
    unsigned best = 0;
    u64 best_idx = idx;
    for (; idx < stop; idx++) {
        bool capped;
        unsigned turns = play(deck, size, cap, &capped);
        if (capped) {
            unsigned slot = atomicAdd(&d_log_count, 1);
            if (slot < LOG_CAPACITY) {
                d_log[slot].index = idx;
                d_log[slot].turns = turns;
            }
        } else if (turns > best) {
            best = turns;
            best_idx = idx;
        }
        next_permutation(deck, size);
    }
    atomicMax(&d_best, ((u64)best << 46) | best_idx);
}

// ---- host side ----------------------------------------------------------------------------

static std::string deck_string(const uint8_t *deck, int size) {
    const char sym[] = {'-', 'J', 'Q', 'K', 'A'};
    std::string s;
    for (int i = 0; i < size; i++) {
        if (i == size / 2) s += '/';
        s += sym[deck[i]];
    }
    return s;
}

// Exact classification: true if the game reaches a trick-boundary state it has seen before.
// *turns gets the turn count at the repeat (infinite) or at the end (finite).
static bool is_infinite(const uint8_t *deck, int size, u64 *turns) {
    std::deque<uint8_t> hand[2];
    for (int i = 0; i < size / 2; i++) {
        hand[0].push_back(deck[i]);
        hand[1].push_back(deck[size / 2 + i]);
    }
    std::set<std::string> seen;
    std::vector<uint8_t> pile;
    int cur = 0;
    *turns = 0;
    while (!hand[0].empty() && !hand[1].empty()) {
        std::string key(hand[0].begin(), hand[0].end());
        key += (char)9;
        key.append(hand[1].begin(), hand[1].end());
        key += (char)(10 + cur);
        if (!seen.insert(key).second)
            return true;
        bool battle = false;
        int to_play = 1;
        while (to_play > 0) {
            if (hand[cur].empty()) break;
            uint8_t c = hand[cur].front();
            hand[cur].pop_front();
            ++*turns;
            pile.push_back(c);
            if (c == 0) {
                if (battle) to_play--;
                else cur ^= 1;
            } else {
                battle = true;
                to_play = c;
                cur ^= 1;
            }
        }
        cur ^= 1;
        hand[cur].insert(hand[cur].end(), pile.begin(), pile.end());
        pile.clear();
    }
    return false;
}

int main(int argc, char **argv) {
    int size = 24, courts = 4;
    u64 start = 0, count = 0;
    unsigned cap = 20000;
    std::string output;
    for (int i = 1; i + 1 < argc; i += 2) {
        const char *f = argv[i], *v = argv[i + 1];
        if (!strcmp(f, "--size")) size = atoi(v);
        else if (!strcmp(f, "--courts")) courts = atoi(v);
        else if (!strcmp(f, "--start")) start = (u64)strtod(v, nullptr);
        else if (!strcmp(f, "--count")) count = (u64)strtod(v, nullptr);
        else if (!strcmp(f, "--cap")) cap = (unsigned)atoi(v);
        else if (!strcmp(f, "--output")) output = v;
        else { fprintf(stderr, "unknown option %s\n", f); return 1; }
    }
    if (size % 2 || size > MAX_SIZE || 4 * courts > size) {
        fprintf(stderr, "need even size <= %d with 4*courts <= size\n", MAX_SIZE);
        return 1;
    }
    int counts[NUM_TYPES] = {size - 4 * courts, courts, courts, courts, courts};
    double approx = 1;
    for (int t = 0, n = 0; t < NUM_TYPES; t++)
        for (int k = 1; k <= counts[t]; k++) approx = approx * ++n / k;
    if (approx >= 1.4e17) {
        fprintf(stderr, "too many arrangements (%.3g) for 64-bit indexing\n", approx);
        return 1;
    }
    u64 total = multinomial(counts);
    u64 end = count ? (start + count < total ? start + count : total) : total;
    if (output.empty()) output = "small_" + std::to_string(size) + "_c" + std::to_string(courts) + "_gpu.infinite.txt";

    printf("size %d courts %d: %llu arrangements; searching [%llu, %llu), cap %u turns, output %s\n",
           size, courts, total, start, end, cap, output.c_str());
    fflush(stdout);
    FILE *out = fopen(output.c_str(), "ab");
    if (!out) { fprintf(stderr, "cannot open %s\n", output.c_str()); return 1; }

    const u64 per_block = (u64)THREADS * PER_THREAD;
    const unsigned blocks = 70 * 16;
    const u64 per_launch = per_block * blocks;
    u64 zero = 0;
    unsigned zero32 = 0;
    CUDA_CHECK(cudaMemcpyToSymbol(d_best, &zero, sizeof(zero)));

    u64 infinite = 0, capped_finite = 0, dropped = 0;
    std::vector<Candidate> cands(LOG_CAPACITY);
    auto t0 = std::chrono::steady_clock::now();
    auto last = t0;
    for (u64 pos = start; pos < end; pos += per_launch) {
        u64 stop = pos + per_launch < end ? pos + per_launch : end;
        CUDA_CHECK(cudaMemcpyToSymbol(d_log_count, &zero32, sizeof(zero32)));
        unsigned nblocks = (unsigned)((stop - pos + per_block - 1) / per_block);
        search<<<nblocks, THREADS>>>(pos, stop, size, counts[0], counts[1], counts[2], counts[3], counts[4], cap);
        CUDA_CHECK(cudaGetLastError());
        CUDA_CHECK(cudaDeviceSynchronize());

        unsigned n;
        CUDA_CHECK(cudaMemcpyFromSymbol(&n, d_log_count, sizeof(n)));
        if (n > LOG_CAPACITY) { dropped += n - LOG_CAPACITY; n = LOG_CAPACITY; }
        if (n) CUDA_CHECK(cudaMemcpyFromSymbol(cands.data(), d_log, n * sizeof(Candidate)));
        for (unsigned i = 0; i < n; i++) {
            uint8_t deck[MAX_SIZE];
            unrank(cands[i].index, size, counts, deck);
            u64 turns;
            if (is_infinite(deck, size, &turns)) {
                infinite++;
                fprintf(out, "%llu %s\n", turns, deck_string(deck, size).c_str());
            } else {
                capped_finite++;
                printf("\nlong finite game (passed cap): %llu turns %s\n", turns, deck_string(deck, size).c_str());
            }
        }
        if (n) fflush(out);

        auto now = std::chrono::steady_clock::now();
        if (std::chrono::duration<double>(now - last).count() >= 10 || stop == end) {
            last = now;
            double secs = std::chrono::duration<double>(now - t0).count();
            double done = (double)(stop - start);
            double rate = done / secs;
            printf("\r%.0f s: next_start=%llu  %.3f%% of range  %.2fB/s  ETA %.1f h  infinite=%llu    ",
                   secs, stop, 100.0 * done / (end - start), rate / 1e9, (end - stop) / rate / 3600, infinite);
            fflush(stdout);
        }
    }
    fclose(out);

    u64 best;
    CUDA_CHECK(cudaMemcpyFromSymbol(&best, d_best, sizeof(best)));
    uint8_t deck[MAX_SIZE];
    unrank(best & ((1ULL << 46) - 1), size, counts, deck);
    double secs = std::chrono::duration<double>(std::chrono::steady_clock::now() - t0).count();
    printf("\nDONE [%llu, %llu) in %.1f s: %llu infinite (written to %s), %llu long finite past cap, %llu dropped\n",
           start, end, secs, infinite, output.c_str(), capped_finite, dropped);
    printf("longest finite game: %llu turns %s\n", best >> 46, deck_string(deck, size).c_str());
    return 0;
}

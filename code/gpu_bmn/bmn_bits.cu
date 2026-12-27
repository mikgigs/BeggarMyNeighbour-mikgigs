// Exhaustive GPU search for non-terminating Beggar-My-Neighbour games, bitboard version.
//
// No game state lives in memory. A hand is a 64-bit mask (bit i set = the card i from the top is a
// court), a 32-bit list of court ranks (2 bits each, top court first), and a length. So:
//  - a run of blanks is skipped in one step with count-trailing-zeros
//  - picking up the pile is one shift-and-or
//  - blanks in the pile need no work at all (they are zero bits)
//
// An arrangement is (court position mask, rank order): index = combo_index * R + rank_index, where
// R is the number of orderings of the courts. Masks advance in numeric order (Gosper's hack), rank
// orders come from a table. Player 1 gets the first size/2 positions and leads. Rules match the
// reference Python implementation.
//
// Every launch checks that the GPU really played the number of games it was given.
//
// Two optional reductions, for aiming a search at where infinite decks live:
//  --max-run R   only layouts whose longest blank run (over the whole deck) is at most R. The masks
//                are listed on the host, and index = position in that list * orderings + rank_index.
//  --family 1    play one deck per A/K family (same slots, Aces and Kings swapped around), then replay
//                every member of a family whose representative is infinite. Courts 3 and 4 only: at
//                courts=2 families are not complete. This misses a family only if its representative
//                is finite while another member is infinite; hits report any incomplete family.
//  --jack 1      Jack-only regime: only Jacks ever win a trick, so no Q, K or A gets 2 blanks paid. Then
//                Q, K and A can't be told apart, so one letter H stands for all three: a game stops the
//                moment an H gets 2 blanks paid, and each hit is a class, written with H, in which
//                every assignment of Q, K, A to the H slots is infinite. Each hit replays a few real
//                decks to check that. This finds nothing outside the regime (e.g. Queens winning).
//  --level 2     the same one step up: Jacks and Queens may win, no K or A gets 3 blanks paid, so H stands
//                for K and A. --jack 1 is --level 1. Level 2 classes include those of level 1.
// With any of them, --start and --count number the reduced arrangements.
//
// For hunting loops rather than deals:
//  --split K     player 1 starts with K cards instead of half the deck. Player 1 still leads.
//  --sample N    play N uniformly random positions instead of enumerating. --seed S picks the stream.
//  --blocks 1    with --sample, size 52 and --split 50: random positions with the skeleton of the known
//                reachable cycles. Hands --J....J- / J-, the 45 middle slots holding one Jack and all of Q, K, A.
//  --skeleton 1  with --level 2 --courts 4 and --split size-2: every position with hands --J....J- / J-. The
//                middle holds one Jack, the Queens and the H cards, so a position is a mask and an order.
//  --layouts F   only the blank layouts of the decks in file F (the last word on each line is the deck).
//  --front F     with --layouts: F opens every layout, and only rank orders with F's exact courts there are played.
//  --order P     with --layouts: only rank orders fitting P, one character per court in deal order: . any,
//                n not a Jack, J Q K A exact.
//  --skip-level1 1  with --level 2: count games that stay Jack-only up to the cap, without reporting them,
//                so only decks those patterns don't cover cost CPU time.
//
// Usage: bmn_bits --size 42 --courts 2 [--start I] [--count N] [--cap 20000] [--output FILE]
//                 [--max-run R] [--family 1] [--jack 1] [--level 2] [--split K] [--sample N] [--seed S] [--max-seconds S] [--plan 1]
// --max-seconds stops cleanly after S seconds and prints where to resume. --plan 1 prints the counts
// and exits without touching the GPU.

#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <cstdint>
#include <chrono>
#include <string>
#include <set>
#include <deque>
#include <vector>
#include <algorithm>
#include <random>
#include <fstream>
#include <sstream>
#ifdef _MSC_VER
#include <intrin.h>
#endif

#define CUDA_CHECK(call) do { \
    cudaError_t err_ = (call); \
    if (err_ != cudaSuccess) { \
        fprintf(stderr, "CUDA error %s at %s:%d: %s\n", #call, __FILE__, __LINE__, cudaGetErrorString(err_)); \
        exit(1); \
    } \
} while (0)

#define MAX_SIZE 52             // project rule: decks never exceed 52 cards
#define MAX_COURTS 16
#define THREADS 256
#define PER_THREAD 1024
#define BLOCKS 1120
#define LOG_CAPACITY (1 << 16)

typedef unsigned long long u64;
typedef unsigned int u32;

struct Candidate {
    u64 mask;
    u32 ranks;
    u32 turns;
};

__device__ u32 d_log_count;
__device__ Candidate d_log[LOG_CAPACITY];
__device__ u64 d_played;        // games really played this launch
__device__ u64 d_turns;         // cards really played this launch
__device__ u64 d_skipped;       // capped games left out by --skip-level1 this launch
__device__ u64 d_best;          // (turns << 46) | index of the longest finite game

__host__ __device__ inline int trailing_zeros(u64 x) {   // x != 0
#ifdef __CUDA_ARCH__
    return __ffsll((long long)x) - 1;
#else
    unsigned long r;
    _BitScanForward64(&r, x);
    return (int)r;
#endif
}

__host__ __device__ inline int popcount(u64 x) {
#ifdef __CUDA_ARCH__
    return __popcll(x);
#else
    return (int)__popcnt64(x);
#endif
}

// Plays one game; returns the number of turns. *capped is set if it reached `cap` turns.
__host__ __device__ inline u32 play_bits(u64 mask, u32 ranks, int size, u32 cap, bool *capped, int level = 0, int split = 0, bool *above_level1 = nullptr) {
    const int half = split ? split : size / 2;
    u64 ma = mask & ((1ULL << half) - 1), mb = mask >> half;
    int ca = popcount(ma), cb = popcount(mb);
    u32 ra = (u32)(ranks & ((1ULL << (2 * ca)) - 1)), rb = (u32)((u64)ranks >> (2 * ca));
    int la = half, lb = size - half;
    u64 mp = 0;
    u32 rp = 0;
    int lp = 0, cp = 0, pen = 0;
    u32 turns = 0;
    *capped = false;

#define SWAP_HANDS() do { \
        u64 m_ = ma; ma = mb; mb = m_; \
        u32 r_ = ra; ra = rb; rb = r_; \
        int l_ = la; la = lb; lb = l_; \
        int c_ = ca; ca = cb; cb = c_; \
    } while (0)

    while (true) {
        // Blanks on top of the mover's hand (all of it if there is no court).
        const int a = ma ? trailing_zeros(ma) : la;
        if (pen == 0) {
            // Free play: the players alternate blanks until one meets a court or runs out.
            const int b = mb ? trailing_zeros(mb) : lb;
            const int n = a < b ? a : b;
            ma >>= n; mb >>= n;
            la -= n; lb -= n;
            lp += 2 * n;
            turns += 2 * n;
            if (a > b) {
                // The mover has one more blank; then the other player is stuck or has a court.
                ma >>= 1;
                la--;
                lp++;
                turns++;
                SWAP_HANDS();
            }
            if (la == 0)
                return turns;
        } else {
            // The mover pays up to `pen` blanks.
            const int k = a < pen ? a : pen;
            if (above_level1 && pen >= 2 && k >= 2)
                *above_level1 = true;
            ma >>= k;
            la -= k;
            lp += k;
            turns += k;
            if (k == pen) {
                if (level && pen > level)
                    return turns;   // an H was paid in full: this deck left the regime
                // Paid in full: the other player takes the pile and leads.
                mb |= mp << lb;
                rb |= rp << (2 * cb);
                lb += lp;
                cb += cp;
                mp = 0; rp = 0; lp = 0; cp = 0; pen = 0;
                SWAP_HANDS();
                if (lb == 0)
                    return turns;
                if (turns >= cap) {
                    *capped = true;
                    return turns;
                }
                continue;
            }
            if (la == 0)
                return turns;
        }
        // The mover's top card is a court: play it, and the other player must pay.
        const u32 rank = ra & 3;
        ra >>= 2;
        ca--;
        ma >>= 1;
        la--;
        mp |= 1ULL << lp;
        rp |= rank << (2 * cp);
        lp++;
        cp++;
        turns++;
        pen = (int)rank + 1;
        SWAP_HANDS();
    }
#undef SWAP_HANDS
}

// Next mask with the same number of set bits, in numeric order.
__device__ inline u64 next_combination(u64 m) {
    const u64 c = m & (~m + 1);
    const u64 r = m + c;
    return (((r ^ m) >> 2) >> trailing_zeros(c)) | r;
}

// The combo_index-th mask with k set bits, in numeric order. binom[n * 17 + i] = C(n, i).
__device__ inline u64 unrank_combination(u64 combo_index, int k, const u64 *binom) {
    u64 mask = 0;
    int n = MAX_SIZE;
    for (int i = k; i >= 1; i--) {
        while (binom[n * (MAX_COURTS + 1) + i] > combo_index) n--;
        mask |= 1ULL << n;
        combo_index -= binom[n * (MAX_COURTS + 1) + i];
    }
    return mask;
}

__global__ void search(u64 start, u64 end, int size, int k, u64 R, u32 cap,
                       const u32 *rank_table, const u64 *binom, const u64 *mask_table, int level, int split, bool skip_level1) {
    u64 tid = (u64)blockIdx.x * blockDim.x + threadIdx.x;
    u64 idx = start + tid * PER_THREAD;
    if (idx >= end) return;
    const u64 stop = idx + PER_THREAD < end ? idx + PER_THREAD : end;
    u64 mask_index = idx / R;
    u64 mask = mask_table ? mask_table[mask_index] : unrank_combination(mask_index, k, binom);
    u64 rank_index = idx % R;
    u32 best = 0;
    u64 best_idx = idx;
    u64 total_turns = 0;
    const u64 first = idx;
    for (; idx < stop; idx++) {
        const u32 ranks = rank_table[rank_index];
        bool capped, above_level1 = false;
        const u32 turns = play_bits(mask, ranks, size, cap, &capped, level, split, &above_level1);
        total_turns += turns;
        if (capped && skip_level1 && !above_level1) {
            atomicAdd(&d_skipped, 1ULL);
        } else if (capped) {
            u32 slot = atomicAdd(&d_log_count, 1u);
            if (slot < LOG_CAPACITY) {
                d_log[slot].mask = mask;
                d_log[slot].ranks = ranks;
                d_log[slot].turns = turns;
            }
        } else if (turns > best) {
            best = turns;
            best_idx = idx;
        }
        if (++rank_index == R) {
            rank_index = 0;
            mask_index++;
            if (idx + 1 < stop)
                mask = mask_table ? mask_table[mask_index] : next_combination(mask);
        }
    }
    atomicAdd(&d_played, stop - first);
    atomicAdd(&d_turns, total_turns);
    atomicMax(&d_best, ((u64)best << 46) | best_idx);
}

__device__ inline u64 next_random(u64 *state) {
    u64 z = (*state += 0x9E3779B97F4A7C15ULL);
    z = (z ^ (z >> 30)) * 0xBF58476D1CE4E5B9ULL;
    z = (z ^ (z >> 27)) * 0x94D049BB133111EBULL;
    return z ^ (z >> 31);
}

// Random positions: k distinct court slots (Floyd's method), then a random rank order.
__global__ void sample_games(u64 start, u64 end, int size, int k, u64 R, u32 cap,
                             const u32 *rank_table, int level, int split, u64 seed, bool skip_level1, bool blocks) {
    u64 tid = (u64)blockIdx.x * blockDim.x + threadIdx.x;
    u64 idx = start + tid * PER_THREAD;
    if (idx >= end) return;
    const u64 stop = idx + PER_THREAD < end ? idx + PER_THREAD : end;
    u32 best = 0;
    u64 best_idx = idx;
    u64 total_turns = 0;
    const u64 first = idx;
    for (; idx < stop; idx++) {
        u64 state = seed ^ (idx * 0xD1342543DE82EF95ULL);
        u64 mask = 0;
        u32 ranks;
        if (blocks) {
            // Fixed courts: the Jack at position 2, and at 48 and 50. Thirteen more among slots 3..47.
            u64 middle = 0;
            for (int j = 45 - 13; j < 45; j++) {
                const u64 t = ((next_random(&state) >> 32) * (u64)(j + 1)) >> 32;
                middle |= (middle >> t) & 1 ? 1ULL << j : 1ULL << t;
            }
            mask = (1ULL << 2) | (middle << 3) | (1ULL << 48) | (1ULL << 50);
            // Twelve non-Jack ranks, with the fourth Jack put among the thirteen.
            const u32 others = rank_table[((next_random(&state) >> 32) * R) >> 32];
            const int shift = 2 * (int)(((next_random(&state) >> 32) * 13ULL) >> 32);
            const u32 low = others & ((1u << shift) - 1);
            const u32 high = shift >= 24 ? 0 : others >> shift;
            ranks = (low | (shift >= 24 ? 0 : high << (shift + 2))) << 2;
        } else {
            for (int j = size - k; j < size; j++) {
                const u64 t = ((next_random(&state) >> 32) * (u64)(j + 1)) >> 32;
                mask |= (mask >> t) & 1 ? 1ULL << j : 1ULL << t;
            }
            ranks = rank_table[((next_random(&state) >> 32) * R) >> 32];
        }
        bool capped, above_level1 = false;
        const u32 turns = play_bits(mask, ranks, size, cap, &capped, level, split, &above_level1);
        total_turns += turns;
        if (capped && skip_level1 && !above_level1) {
            atomicAdd(&d_skipped, 1ULL);
        } else if (capped) {
            u32 slot = atomicAdd(&d_log_count, 1u);
            if (slot < LOG_CAPACITY) {
                d_log[slot].mask = mask;
                d_log[slot].ranks = ranks;
                d_log[slot].turns = turns;
            }
        } else if (turns > best) {
            best = turns;
            best_idx = idx;
        }
    }
    atomicAdd(&d_played, stop - first);
    atomicAdd(&d_turns, total_turns);
    atomicMax(&d_best, ((u64)best << 46) | (best_idx & ((1ULL << 46) - 1)));
}

// ---- host side ----------------------------------------------------------------------------

static int g_split = 0;   // cards in player 1's hand at the start, 0 = half the deck

static void expand_deck(u64 mask, u32 ranks, int size, uint8_t *deck) {
    for (int i = 0; i < size; i++) {
        if ((mask >> i) & 1) {
            deck[i] = (uint8_t)((ranks & 3) + 1);
            ranks >>= 2;
        } else {
            deck[i] = 0;
        }
    }
}

static std::string deck_string(const uint8_t *deck, int size) {
    const char sym[] = {'-', 'J', 'Q', 'K', 'A'};
    std::string s;
    for (int i = 0; i < size; i++) {
        if (i == (g_split ? g_split : size / 2)) s += '/';
        s += sym[deck[i]];
    }
    return s;
}

// Reference rules with exact cycle detection: true if a trick-boundary state repeats.
// *turns gets the turn count at the repeat (infinite) or at the end (finite).
// With a level, the lowest H (standing for every H) being paid in full ends the game as not infinite.
static bool is_infinite(const uint8_t *deck, int size, u64 *turns, int level = 0) {
    std::deque<uint8_t> hand[2];
    const int first_hand = g_split ? g_split : size / 2;
    for (int i = 0; i < size; i++)
        hand[i < first_hand ? 0 : 1].push_back(deck[i]);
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
        int to_play = 1, court = 0;
        while (to_play > 0) {
            if (hand[cur].empty()) break;
            uint8_t c = hand[cur].front();
            hand[cur].pop_front();
            ++*turns;
            pile.push_back(c);
            if (c == 0) {
                if (battle) {
                    to_play--;
                    if (level && to_play == 0 && court > level) return false;
                } else {
                    cur ^= 1;
                }
            } else {
                battle = true;
                to_play = c;
                court = c;
                cur ^= 1;
            }
        }
        cur ^= 1;
        hand[cur].insert(hand[cur].end(), pile.begin(), pile.end());
        pile.clear();
    }
    return false;
}

// Random games: the bitboard play must match the reference rules exactly.
static void verify_rules(int size, int k, const std::vector<u32> &rank_table, u32 cap) {
    std::mt19937_64 rng(12345);
    std::vector<int> pos(size);
    for (int i = 0; i < size; i++) pos[i] = i;
    const int trials = 200000;
    for (int t = 0; t < trials; t++) {
        std::shuffle(pos.begin(), pos.end(), rng);
        u64 mask = 0;
        for (int i = 0; i < k; i++) mask |= 1ULL << pos[i];
        u32 ranks = rank_table[rng() % rank_table.size()];
        uint8_t deck[MAX_SIZE];
        expand_deck(mask, ranks, size, deck);
        u64 want;
        bool inf = is_infinite(deck, size, &want);
        bool capped;
        u32 got = play_bits(mask, ranks, size, cap, &capped, 0, g_split);
        if (inf ? !capped : (!capped && got != want) ) {
            fprintf(stderr, "RULES MISMATCH %s: reference %llu%s, bitboard %u%s\n", deck_string(deck, size).c_str(),
                    want, inf ? " (infinite)" : "", got, capped ? " (capped)" : "");
            exit(1);
        }
    }
    printf("rules check: %d random games match the reference\n", trials);
    fflush(stdout);
}

// The same for the regime version of both players, on decks written with H.
static void verify_level_rules(int size, int k, const std::vector<u32> &level_table, u32 cap, int level) {
    std::mt19937_64 rng(54321);
    std::vector<int> pos(size);
    for (int i = 0; i < size; i++) pos[i] = i;
    const int trials = 200000;
    for (int t = 0; t < trials; t++) {
        std::shuffle(pos.begin(), pos.end(), rng);
        u64 mask = 0;
        for (int i = 0; i < k; i++) mask |= 1ULL << pos[i];
        u32 ranks = level_table[rng() % level_table.size()];
        uint8_t deck[MAX_SIZE];
        expand_deck(mask, ranks, size, deck);
        u64 want;
        bool inf = is_infinite(deck, size, &want, level);
        bool capped;
        u32 got = play_bits(mask, ranks, size, cap, &capped, level, g_split);
        if (inf ? !capped : (!capped && got != want)) {
            fprintf(stderr, "LEVEL RULES MISMATCH %s: reference %llu%s, bitboard %u%s\n", deck_string(deck, size).c_str(),
                    want, inf ? " (infinite)" : "", got, capped ? " (capped)" : "");
            exit(1);
        }
    }
    printf("level rules check: %d random games match the reference\n", trials);
    fflush(stdout);
}

// The deck as a class string: the stand-in rank, one above the level, is written H.
static std::string class_string(const uint8_t *deck, int size, int level) {
    std::string s = deck_string(deck, size);
    std::replace(s.begin(), s.end(), "-JQKA"[level + 1], 'H');
    return s;
}

// A real deck of the class, with the ranks above the level assigned to the H slots in random order.
static void real_member(u64 mask, u32 ranks, int size, int k, int courts, int level, std::mt19937_64 &rng, uint8_t *deck) {
    std::vector<u32> letters;
    for (u32 r = level; r <= 3; r++)
        for (int c = 0; c < courts; c++) letters.push_back(r);
    std::shuffle(letters.begin(), letters.end(), rng);
    u32 real = 0;
    size_t next = 0;
    for (int i = 0; i < k; i++) {
        const u32 r = (ranks >> (2 * i)) & 3;
        real |= ((int)r == level ? letters[next++] : r) << (2 * i);
    }
    expand_deck(mask, real, size, deck);
}

// Number of layouts with k courts in `size` positions whose longest blank run is at most r.
static u64 count_layouts(int size, int k, int r) {
    const int blanks = size - k;
    std::vector<u64> ways(blanks + 1, 0);
    ways[0] = 1;
    for (int gap = 0; gap <= k; gap++) {
        std::vector<u64> next(blanks + 1, 0);
        for (int used = 0; used <= blanks; used++)
            for (int g = 0; g <= r && used + g <= blanks; g++)
                next[used + g] += ways[used];
        ways = next;
    }
    return ways[blanks];
}

// Lists those layouts as masks.
static void list_layouts(int pos, int left, int r, int size, u64 mask, std::vector<u64> &out) {
    if (left == 0) {
        if (size - pos <= r) out.push_back(mask);
        return;
    }
    for (int p = pos; p <= pos + r && p + left <= size; p++)
        list_layouts(p + 1, left - 1, r, size, mask | (1ULL << p), out);
}

// The family representative: among Kings and Aces, top to bottom, all the Kings come first.
static bool is_family_representative(u32 ranks, int k) {
    bool seen_ace = false;
    for (int i = 0; i < k; i++) {
        const u32 r = (ranks >> (2 * i)) & 3;
        if (r == 3) seen_ace = true;
        else if (r == 2 && seen_ace) return false;
    }
    return true;
}

// Every A/K re-assignment of a deck, by the rank list.
static std::vector<u32> family_members(u32 ranks, int k, int courts) {
    std::vector<int> slots;
    u32 base = ranks;
    for (int i = 0; i < k; i++) {
        if (((ranks >> (2 * i)) & 3) >= 2) {
            slots.push_back(i);
            base = (base & ~(3u << (2 * i))) | (2u << (2 * i));
        }
    }
    std::vector<u32> members;
    std::vector<char> ace(slots.size(), 0);
    std::fill(ace.end() - courts, ace.end(), (char)1);
    do {
        u32 m = base;
        for (size_t i = 0; i < slots.size(); i++)
            if (ace[i]) m |= 1u << (2 * slots[i]);
        members.push_back(m);
    } while (std::next_permutation(ace.begin(), ace.end()));
    return members;
}

int main(int argc, char **argv) {
    int size = 24, courts = 4, max_run = -1;
    bool family = false, plan = false, skip_level1 = false, blocks = false, skeleton = false;
    std::string layouts_file, front, rank_pattern;
    int level = 0;
    double max_seconds = 0;
    u64 start = 0, count = 0, sample = 0, seed = 1;
    u32 cap = 20000;
    std::string output;
    for (int i = 1; i + 1 < argc; i += 2) {
        const char *f = argv[i], *v = argv[i + 1];
        if (!strcmp(f, "--size")) size = atoi(v);
        else if (!strcmp(f, "--courts")) courts = atoi(v);
        else if (!strcmp(f, "--start")) start = (u64)strtod(v, nullptr);
        else if (!strcmp(f, "--count")) count = (u64)strtod(v, nullptr);
        else if (!strcmp(f, "--cap")) cap = (u32)atoi(v);
        else if (!strcmp(f, "--output")) output = v;
        else if (!strcmp(f, "--max-run")) max_run = atoi(v);
        else if (!strcmp(f, "--family")) family = atoi(v) != 0;
        else if (!strcmp(f, "--jack")) level = atoi(v) != 0 ? 1 : 0;
        else if (!strcmp(f, "--level")) level = atoi(v);
        else if (!strcmp(f, "--split")) g_split = atoi(v);
        else if (!strcmp(f, "--layouts")) layouts_file = v;
        else if (!strcmp(f, "--front")) front = v;
        else if (!strcmp(f, "--order")) rank_pattern = v;
        else if (!strcmp(f, "--blocks")) blocks = atoi(v) != 0;
        else if (!strcmp(f, "--skeleton")) skeleton = atoi(v) != 0;
        else if (!strcmp(f, "--skip-level1")) skip_level1 = atoi(v) != 0;
        else if (!strcmp(f, "--sample")) sample = (u64)strtod(v, nullptr);
        else if (!strcmp(f, "--seed")) seed = (u64)strtod(v, nullptr);
        else if (!strcmp(f, "--max-seconds")) max_seconds = atof(v);
        else if (!strcmp(f, "--plan")) plan = atoi(v) != 0;
        else { fprintf(stderr, "unknown option %s\n", f); return 1; }
    }
    const int k = 4 * courts;
    if (size % 2 || size > MAX_SIZE || k > size || courts < 1 || courts > 4) {
        fprintf(stderr, "need even size <= %d, courts 1-4, 4*courts <= size\n", MAX_SIZE);
        return 1;
    }

    // Rank orders: every arrangement of `courts` copies of each rank, 2 bits per court.
    std::vector<int> order;
    for (int r = 0; r < 4; r++)
        for (int c = 0; c < courts; c++) order.push_back(r);
    std::vector<u32> rank_table;
    do {
        u32 packed = 0;
        for (int i = 0; i < k; i++) packed |= (u32)order[i] << (2 * i);
        rank_table.push_back(packed);
    } while (std::next_permutation(order.begin(), order.end()));
    const u64 all_orders = rank_table.size();

    // The rules check below sees every rank order, even if the search then plays only some.
    std::vector<u32> search_ranks;
    if (level < 0 || level > 2 || (family && level)) {
        fprintf(stderr, "--level must be 0-2, and doesn't combine with --family, which it already covers\n");
        return 1;
    }
    if (skeleton && (level != 2 || courts != 4 || g_split != size - 2 || sample || family || max_run >= 0)) {
        fprintf(stderr, "--skeleton needs --level 2 --courts 4 --split size-2, and no sample, family or max-run\n");
        return 1;
    }
    if (blocks && (size != 52 || courts != 4 || g_split != 50 || !sample || level || family)) {
        fprintf(stderr, "--blocks needs --size 52 --courts 4 --split 50 --sample N, and no level or family\n");
        return 1;
    }
    if (skeleton) {
        // Orders of the 13 middle courts: one Jack (rank 0), four Queens (1), eight H (2).
        // The fixed Jacks at positions 2, size-4 and size-2 are ranks 0 in the packed list.
        std::vector<int> order{0};
        for (int c = 0; c < 4; c++) order.push_back(1);
        for (int c = 0; c < 8; c++) order.push_back(2);
        do {
            u32 packed = 0;
            for (int i = 0; i < 13; i++) packed |= (u32)order[i] << (2 * (i + 1));
            search_ranks.push_back(packed);
        } while (std::next_permutation(order.begin(), order.end()));
    } else if (blocks) {
        std::vector<int> others;
        for (int r = 1; r <= 3; r++)
            for (int c = 0; c < 4; c++) others.push_back(r);
        do {
            u32 packed = 0;
            for (int i = 0; i < 12; i++) packed |= (u32)others[i] << (2 * i);
            search_ranks.push_back(packed);
        } while (std::next_permutation(others.begin(), others.end()));
    } else if (level) {
        // Ranks below the level keep their own value; everything above is one rank, the stand-in.
        std::vector<int> level_order;
        for (int r = 0; r < level; r++)
            for (int c = 0; c < courts; c++) level_order.push_back(r);
        while ((int)level_order.size() < k) level_order.push_back(level);
        do {
            u32 packed = 0;
            for (int i = 0; i < k; i++) packed |= (u32)level_order[i] << (2 * i);
            search_ranks.push_back(packed);
        } while (std::next_permutation(level_order.begin(), level_order.end()));
    } else if (family) {
        if (courts < 3) {
            fprintf(stderr, "--family needs courts 3 or 4: A/K families are not complete at courts=2\n");
            return 1;
        }
        for (u32 packed : rank_table)
            if (is_family_representative(packed, k)) search_ranks.push_back(packed);
    } else {
        search_ranks = rank_table;
    }
    if (!front.empty()) {
        if (layouts_file.empty() || level || family || sample || skeleton || blocks) {
            fprintf(stderr, "--front needs --layouts, and no level, family, sample, skeleton or blocks\n");
            return 1;
        }
        u32 want = 0;
        int fixed = 0;
        for (char c : front) {
            if (c == '-') continue;
            const int r = c == 'J' ? 0 : c == 'Q' ? 1 : c == 'K' ? 2 : c == 'A' ? 3 : -1;
            if (r < 0) { fprintf(stderr, "bad --front %s\n", front.c_str()); return 1; }
            want |= (u32)r << (2 * fixed++);
        }
        const u32 low = fixed >= 16 ? 0xFFFFFFFFu : (1u << (2 * fixed)) - 1;
        std::vector<u32> kept;
        for (u32 packed : search_ranks)
            if ((packed & low) == want) kept.push_back(packed);
        search_ranks.swap(kept);
        if (search_ranks.empty()) { fprintf(stderr, "--front %s fits no rank order\n", front.c_str()); return 1; }
    }
    if (!rank_pattern.empty()) {
        if (layouts_file.empty() || (int)rank_pattern.size() != 4 * courts) {
            fprintf(stderr, "--order needs --layouts and one character per court\n");
            return 1;
        }
        std::vector<u32> kept;
        for (u32 packed : search_ranks) {
            bool fits = true;
            for (int i = 0; i < (int)rank_pattern.size() && fits; i++) {
                const int r = (packed >> (2 * i)) & 3;
                const char c = rank_pattern[i];
                fits = c == '.' || (c == 'n' && r != 0) || (c == 'J' && r == 0) || (c == 'Q' && r == 1) || (c == 'K' && r == 2) || (c == 'A' && r == 3);
            }
            if (fits) kept.push_back(packed);
        }
        search_ranks.swap(kept);
        if (search_ranks.empty()) { fprintf(stderr, "--order %s fits no rank order\n", rank_pattern.c_str()); return 1; }
    }
    const u64 R = search_ranks.size();

    // binom[n * 17 + i] = C(n, i), for i up to 16.
    std::vector<u64> binom((MAX_SIZE + 2) * (MAX_COURTS + 1), 0);
    for (int n = 0; n <= MAX_SIZE + 1; n++) {
        binom[n * (MAX_COURTS + 1)] = 1;
        for (int i = 1; i <= MAX_COURTS && i <= n; i++)
            binom[n * (MAX_COURTS + 1) + i] = binom[(n - 1) * (MAX_COURTS + 1) + i - 1] + binom[(n - 1) * (MAX_COURTS + 1) + i];
    }
    u64 masks = binom[size * (MAX_COURTS + 1) + k];
    std::vector<u64> mask_list;
    if (max_run >= 0) {
        masks = count_layouts(size, k, max_run);
        if (masks > 1000000000ULL) {
            fprintf(stderr, "too many layouts to list (%llu), lower --max-run\n", masks);
            return 1;
        }
        if (!plan) {
            mask_list.reserve(masks);
            list_layouts(0, k, max_run, size, 0, mask_list);
            if (mask_list.size() != masks) {
                fprintf(stderr, "LAYOUT COUNT MISMATCH: listed %llu, expected %llu\n", (u64)mask_list.size(), masks);
                return 1;
            }
        }
    }
    if (skeleton) {
        const int middle = size - 7;
        masks = binom[middle * (MAX_COURTS + 1) + 13];
        if (masks > 1600000000ULL) {
            fprintf(stderr, "too many skeleton masks (%llu)\n", masks);
            return 1;
        }
        if (!plan) {
            mask_list.reserve(masks);
            u64 x = (1ULL << 13) - 1;
            const u64 limit = 1ULL << middle;
            while (x < limit) {
                mask_list.push_back((1ULL << 2) | (x << 3) | (1ULL << (size - 4)) | (1ULL << (size - 2)));
                const u64 c = x & (~x + 1);
                const u64 r = x + c;
                x = (((r ^ x) >> 2) / c) | r;
            }
            if (mask_list.size() != masks) {
                fprintf(stderr, "SKELETON COUNT MISMATCH: listed %llu, expected %llu\n", (u64)mask_list.size(), masks);
                return 1;
            }
        }
    }
    if (!layouts_file.empty()) {
        std::ifstream in(layouts_file);
        if (!in) { fprintf(stderr, "cannot read %s\n", layouts_file.c_str()); return 1; }
        std::set<u64> unique_masks;
        std::string line;
        while (std::getline(in, line)) {
            std::istringstream words(line);
            std::string word, deck;
            while (words >> word) deck = word;
            if (deck.empty()) continue;
            u64 m = 0;
            int i = 0;
            for (char c : deck) {
                if (c == '/') continue;
                if (c != '-') m |= 1ULL << i;
                i++;
            }
            if (i != size || popcount(m) != k) {
                fprintf(stderr, "bad deck for this size and courts: %s\n", deck.c_str());
                return 1;
            }
            unique_masks.insert(m);
        }
        mask_list.assign(unique_masks.begin(), unique_masks.end());
        if (!front.empty()) {
            u64 want = 0;
            for (size_t i = 0; i < front.size(); i++)
                if (front[i] != '-') want |= 1ULL << i;
            const u64 low = (1ULL << front.size()) - 1;
            for (u64 m : mask_list)
                if ((m & low) != want) {
                    fprintf(stderr, "a layout in %s doesn't open with --front %s\n", layouts_file.c_str(), front.c_str());
                    return 1;
                }
        }
        masks = mask_list.size();
    }
    const double approx = (double)masks * (double)R;
    if (!sample && approx >= 7e13 * 1024) {   // the longest-game record packs the index into 46 bits at worst
        fprintf(stderr, "too many arrangements (%.3g)\n", approx);
        return 1;
    }
    if (g_split < 0 || g_split >= size) {
        fprintf(stderr, "--split must be between 1 and size - 1\n");
        return 1;
    }
    if (sample && max_run >= 0) {
        fprintf(stderr, "--sample doesn't combine with --max-run\n");
        return 1;
    }
    const u64 total = sample ? sample : masks * R;
    const u64 end = count ? (start + count < total ? start + count : total) : total;
    if (output.empty()) output = "small_" + std::to_string(size) + "_c" + std::to_string(courts) + "_gpu.infinite.txt";

    printf("size %d courts %d: %llu arrangements (%llu masks x %llu rank orders, of %llu masks x %llu); max run %d, family %d, level %d; searching [%llu, %llu), cap %u turns, output %s\n",
           size, courts, total, masks, R, binom[size * (MAX_COURTS + 1) + k], all_orders, max_run, (int)family, level, start, end, cap, output.c_str());
    fflush(stdout);
    if (plan)
        return 0;
    verify_rules(size, k, rank_table, cap);
    if (level) verify_level_rules(size, k, search_ranks, cap, level);

    u32 *d_ranks;
    u64 *d_binom;
    CUDA_CHECK(cudaMalloc(&d_ranks, R * sizeof(u32)));
    CUDA_CHECK(cudaMalloc(&d_binom, binom.size() * sizeof(u64)));
    CUDA_CHECK(cudaMemcpy(d_ranks, search_ranks.data(), R * sizeof(u32), cudaMemcpyHostToDevice));
    CUDA_CHECK(cudaMemcpy(d_binom, binom.data(), binom.size() * sizeof(u64), cudaMemcpyHostToDevice));

    u64 *d_masks = nullptr;
    if (!mask_list.empty()) {
        CUDA_CHECK(cudaMalloc(&d_masks, mask_list.size() * sizeof(u64)));
        CUDA_CHECK(cudaMemcpy(d_masks, mask_list.data(), mask_list.size() * sizeof(u64), cudaMemcpyHostToDevice));
    }

    FILE *out = fopen(output.c_str(), "ab");
    if (!out) { fprintf(stderr, "cannot open %s\n", output.c_str()); return 1; }

    const u64 per_block = (u64)THREADS * PER_THREAD;
    const u64 per_launch = per_block * BLOCKS;
    const u64 zero = 0;
    const u32 zero32 = 0;
    CUDA_CHECK(cudaMemcpyToSymbol(d_best, &zero, sizeof(zero)));

    if (skip_level1 && level != 2) {
        fprintf(stderr, "--skip-level1 needs --level 2\n");
        return 1;
    }
    u64 skipped = 0;
    u64 infinite = 0, capped_finite = 0, dropped = 0, all_turns = 0, incomplete = 0, finished_at = end;
    std::vector<Candidate> cands(LOG_CAPACITY);
    std::mt19937_64 member_rng(777);
    auto t0 = std::chrono::steady_clock::now();
    auto last = t0;
    for (u64 pos = start; pos < end; pos += per_launch) {
        const u64 stop = pos + per_launch < end ? pos + per_launch : end;
        CUDA_CHECK(cudaMemcpyToSymbol(d_log_count, &zero32, sizeof(zero32)));
        CUDA_CHECK(cudaMemcpyToSymbol(d_played, &zero, sizeof(zero)));
        CUDA_CHECK(cudaMemcpyToSymbol(d_turns, &zero, sizeof(zero)));
        CUDA_CHECK(cudaMemcpyToSymbol(d_skipped, &zero, sizeof(zero)));
        const unsigned nblocks = (unsigned)((stop - pos + per_block - 1) / per_block);
        if (sample)
            sample_games<<<nblocks, THREADS>>>(pos, stop, size, k, R, cap, d_ranks, level, g_split, seed, skip_level1, blocks);
        else
            search<<<nblocks, THREADS>>>(pos, stop, size, k, R, cap, d_ranks, d_binom, d_masks, level, g_split, skip_level1);
        CUDA_CHECK(cudaGetLastError());
        CUDA_CHECK(cudaDeviceSynchronize());

        // Never trust a counter: the GPU must have played exactly what it was given.
        u64 played, turns_now;
        CUDA_CHECK(cudaMemcpyFromSymbol(&played, d_played, sizeof(played)));
        CUDA_CHECK(cudaMemcpyFromSymbol(&turns_now, d_turns, sizeof(turns_now)));
        if (played != stop - pos) {
            fprintf(stderr, "\nPLAYED COUNT MISMATCH: gave %llu games, played %llu\n", stop - pos, played);
            return 1;
        }
        all_turns += turns_now;
        u64 skipped_now;
        CUDA_CHECK(cudaMemcpyFromSymbol(&skipped_now, d_skipped, sizeof(skipped_now)));
        skipped += skipped_now;

        u32 n;
        CUDA_CHECK(cudaMemcpyFromSymbol(&n, d_log_count, sizeof(n)));
        if (n > LOG_CAPACITY) { dropped += n - LOG_CAPACITY; n = LOG_CAPACITY; }
        if (n) CUDA_CHECK(cudaMemcpyFromSymbol(cands.data(), d_log, n * sizeof(Candidate)));
        for (u32 i = 0; i < n; i++) {
            uint8_t deck[MAX_SIZE];
            expand_deck(cands[i].mask, cands[i].ranks, size, deck);
            u64 turns;
            if (level) {
                if (is_infinite(deck, size, &turns, level)) {
                    // A class counts once real decks from it have their own repeated positions.
                    for (int m = 0; m < 3; m++) {
                        uint8_t d[MAX_SIZE];
                        real_member(cands[i].mask, cands[i].ranks, size, k, courts, level, member_rng, d);
                        u64 t;
                        if (!is_infinite(d, size, &t)) {
                            fprintf(stderr, "\nCLASS MEMBER NOT INFINITE: %s\n", deck_string(d, size).c_str());
                            return 1;
                        }
                    }
                    infinite++;
                    fprintf(out, "%llu %s\n", turns, class_string(deck, size, level).c_str());
                } else {
                    capped_finite++;
                    printf("\nlong regime game ended: %llu turns %s\n", turns, class_string(deck, size, level).c_str());
                }
                continue;
            }
            if (is_infinite(deck, size, &turns)) {
                if (!family) {
                    infinite++;
                    fprintf(out, "%llu %s\n", turns, deck_string(deck, size).c_str());
                    continue;
                }
                // Replay the whole family: a deck only counts once it has its own repeated position.
                bool complete = true;
                for (u32 member : family_members(cands[i].ranks, k, courts)) {
                    uint8_t d[MAX_SIZE];
                    expand_deck(cands[i].mask, member, size, d);
                    u64 t;
                    if (is_infinite(d, size, &t)) {
                        infinite++;
                        fprintf(out, "%llu %s\n", t, deck_string(d, size).c_str());
                    } else {
                        complete = false;
                    }
                }
                if (!complete) {
                    incomplete++;
                    printf("\nINCOMPLETE A/K FAMILY: %s\n", deck_string(deck, size).c_str());
                }
            } else {
                capped_finite++;
                printf("\nlong finite game (passed cap): %llu turns %s\n", turns, deck_string(deck, size).c_str());
            }
        }
        if (n) fflush(out);

        auto now = std::chrono::steady_clock::now();
        const bool out_of_time = max_seconds > 0 && std::chrono::duration<double>(now - t0).count() >= max_seconds;
        if (std::chrono::duration<double>(now - last).count() >= 10 || stop == end || out_of_time) {
            last = now;
            const double secs = std::chrono::duration<double>(now - t0).count();
            const double done = (double)(stop - start);
            const double rate = done / secs;
            printf("\r%.0f s: next_start=%llu  %.3f%% of range  %.3fB/s  ETA %.2f h  infinite=%llu    ",
                   secs, stop, 100.0 * done / (end - start), rate / 1e9, (end - stop) / rate / 3600, infinite);
            fflush(stdout);
        }
        if (out_of_time) {
            finished_at = stop;
            printf("\nSTOPPED at the time limit: resume with --start %llu\n", stop);
            break;
        }
    }
    fclose(out);

    u64 best;
    CUDA_CHECK(cudaMemcpyFromSymbol(&best, d_best, sizeof(best)));
    const double secs = std::chrono::duration<double>(std::chrono::steady_clock::now() - t0).count();
    printf("\nDONE [%llu, %llu) in %.1f s = %.3fB games/s, %.1fB cards/s, mean %.1f turns: %llu infinite (written to %s), %llu long finite past cap, %llu dropped, %llu incomplete families\n",
           start, finished_at, secs, (finished_at - start) / secs / 1e9, all_turns / secs / 1e9, (double)all_turns / (finished_at - start),
           infinite, output.c_str(), capped_finite, dropped, incomplete);
    if (skip_level1)
        printf("Jack-only classes-at-this-level left out: %llu\n", skipped);
    if (!level)
        printf("longest finite game: %llu turns\n", best >> 46);
    return 0;
}

// solve_junction_c (2026-11-18 22:30): solve_junction_s plus BMN_SPLIT_CHAIN, splitting again level by level
// (iterate and re-split, all threads).
// solve_junction_s (2026-11-18): solve_junction_r plus the deferral practice of solve_blocks_s: BMN_JOB_LIMIT=SECONDS defers a job
// that runs longer (its number is appended to OUTPUT.deferred; hits found before are kept), and BMN_SPLIT_LIST=FILE with
// BMN_SPLIT_SEEN=K replaces the listed jobs by their sub-jobs cut where K cards have been seen (BMN_FIRST_SUB / BMN_LAST_SUB
// then count sub-jobs). Without these variables it behaves exactly as solve_junction_r.
// solve_junction_r (2026-11-17): copy of solve_junction with a job range for resumable chunks: BMN_FIRST_JOB, BMN_LAST_JOB
// (the job list is the same for the same arguments), as in solve_blocks_t.
// Finds loops made of blocks, in any order, with a given junction hand instead of J-. A block runs from one 2-card hand to the next, and its trick program is taken
// from an alphabet. The start is a small hand J- with the big hand leading, the only 2-card hand any known loop has. A card
// is first only blank or court, and a court's rank is settled when it has been paid as many blanks as its lower bound.
// A branch is dropped when a hand falls below 2 cards, when a 2-card hand comes before a block has ended or with the small
// hand leading, or when a trick leaves the alphabet. Which block is being played follows from the play.
//
// Usage: solve_junction SIZE ALPHABET MAX_TRICKS J Q K A THREADS SECONDS OUTPUT MIN_HAND HAND
//   HAND       the small hand at the start and the size of hand that ends a block: - blank, J Q K A exact, X any court
//   ALPHABET   a file with one block per line: winner changes, last courts (J, Q or H)
//   MIN_HAND   keep only loops where the smaller hand reaches this size. The first block must reach it, which loses no
//              loop: every such loop has a start right before the block that reaches it.
// Output: handA/handB mover tricks. Prints the number of branches alive at each trick when it ends.
#include <omp.h>

#include <algorithm>
#include <atomic>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <ctime>
#include <fstream>
#include <mutex>
#include <string>
#include <vector>

static const int MASK = 63, UNKNOWN = -1, OPEN = 5;
static const char NAMES[] = "-JQKA";

struct Node {
    int16_t next[2][3];  // winner change, last court J, Q or H
    bool ends, has_next, court[3];
};

static std::vector<Node> g_trie;
static int g_size, g_max, g_counts[5], g_split_seen, g_courts_total, g_min_hand = 0, g_small = 2;
static std::ofstream g_out;
static std::mutex g_lock;
static std::atomic<long long> g_hits{0};
static std::atomic<bool> g_stop{false};
static time_t g_end;
static thread_local long long t_depth[512];
static long long g_job_limit = 0;
static FILE* g_deferred = nullptr;
static thread_local bool t_def = false;
static thread_local time_t t_dead = 0;
static thread_local unsigned t_cnt = 0;

struct S {
    uint8_t h[2][64];
    uint8_t head[2], len[2];
    int8_t val[52];  // UNKNOWN, 0 blank, 1 to 4 exact, OPEN a court with lower bound in lo
    uint8_t lo[52];
    uint8_t exact[5], open_lo[5];
    uint8_t pile[60];
    uint8_t np, p, battle, paid, cur, winner, blanks, courts, first_block, reached;
    int16_t t, node;
};

static std::vector<S>* g_frontier = nullptr;

static inline int court_class(int rank) { return rank >= 3 ? 2 : rank - 1; }

static void add_block(const std::string& changes, const std::string& courts) {
    int at = 0;
    for (size_t i = 0; i < changes.size(); i++) {
        int bit = changes[i] == '1', c = courts[i] == 'J' ? 0 : courts[i] == 'Q' ? 1 : 2;
        if (g_trie[at].next[bit][c] < 0) {
            Node n;
            memset(&n, 0, sizeof(n));
            memset(n.next, -1, sizeof(n.next));
            g_trie.push_back(n);
            g_trie[at].next[bit][c] = (int16_t)(g_trie.size() - 1);
            g_trie[at].has_next = true;
            g_trie[at].court[c] = true;
        }
        at = g_trie[at].next[bit][c];
    }
    g_trie[at].ends = true;
}

// Exact cards fit their ranks, and the open cards fit the ranks at or above their bounds.
static inline bool fits(const S& s) {
    int need = 0, room = 0;
    for (int r = 4; r >= 1; r--) {
        if (s.exact[r] > g_counts[r]) return false;
        need += s.exact[r] + s.open_lo[r];
        room += g_counts[r];
        if (need > room) return false;
    }
    return true;
}

static bool assign(std::vector<std::vector<int>>& groups, std::vector<int>& low, int i, int* room, std::vector<int>& got) {
    if (i == (int)groups.size()) return true;
    for (int r = 4; r >= low[i]; r--) {
        if (room[r] < (int)groups[i].size()) continue;
        room[r] -= (int)groups[i].size();
        got[i] = r;
        if (assign(groups, low, i + 1, room, got)) return true;
        room[r] += (int)groups[i].size();
    }
    return false;
}

// Back at the start when each card can have the rank of the card whose place it took. That permutation splits the cards
// into orbits, each holding one rank.
static bool close_and_emit(const S& s) {
    if (s.blanks + s.courts != g_size || s.p != 0) return false;
    int first = g_size - g_small;
    if (s.len[0] != first || s.len[1] != g_small) return false;
    int next[52], rank[52];
    for (int i = 0; i < first; i++) next[i] = s.h[0][(s.head[0] + i) & MASK];
    for (int i = 0; i < g_small; i++) next[first + i] = s.h[1][(s.head[1] + i) & MASK];
    bool seen[52] = {};
    int room[5];
    memcpy(room, g_counts, sizeof(room));
    room[0] = g_size - g_courts_total;
    std::vector<std::vector<int>> groups;
    std::vector<int> low;
    for (int i = 0; i < g_size; i++) {
        if (seen[i]) continue;
        int exact = -1, bound = 0;
        std::vector<int> orbit;
        for (int j = i; !seen[j]; j = next[j]) {
            seen[j] = true;
            orbit.push_back(j);
            int v = s.val[j];
            if (v == OPEN) {
                if (s.lo[j] > bound) bound = s.lo[j];
            } else {
                if (exact >= 0 && exact != v) return false;
                exact = v;
            }
        }
        if (exact == 0 && bound > 0) return false;
        if (exact >= 0 && bound > exact) return false;
        if (exact >= 0) {
            if ((room[exact] -= (int)orbit.size()) < 0) return false;
            for (int j : orbit) rank[j] = exact;
        } else {
            groups.push_back(orbit);
            low.push_back(bound);
        }
    }
    std::vector<int> got(groups.size());
    if (!assign(groups, low, 0, room, got)) return false;
    for (size_t g = 0; g < groups.size(); g++)
        for (int j : groups[g]) rank[j] = got[g];
    std::string a, b;
    for (int i = 0; i < first; i++) a += NAMES[rank[i]];
    for (int i = first; i < g_size; i++) b += NAMES[rank[i]];
    std::lock_guard<std::mutex> guard(g_lock);
    g_out << a << "/" << b << " 0 " << s.t << "\n";
    g_out.flush();
    g_hits++;
    return true;
}

// Ends the trick. False when the branch is finished.
static inline bool end_trick(S& s, int rank) {
    int win = s.p ^ 1;
    int at = g_trie[s.node].next[win != s.winner][court_class(rank)];
    if (at < 0) return false;
    int tail = (s.head[win] + s.len[win]) & MASK;
    for (int i = 0; i < s.np; i++) s.h[win][(tail + i) & MASK] = s.pile[i];
    s.len[win] = (uint8_t)(s.len[win] + s.np);
    s.np = 0;
    s.p = (uint8_t)win;
    s.winner = (uint8_t)win;
    s.battle = 0;
    s.t++;
    t_depth[s.t < 512 ? s.t : 511]++;
    int small = s.len[0] < s.len[1] ? s.len[0] : s.len[1];
    if (small < g_small) return false;
    if (small >= g_min_hand) s.reached = 1;
    if (small == g_small) {
        if (!g_trie[at].ends || s.len[win] == g_small) return false;
        if (s.first_block && !s.reached) return false;
        s.first_block = 0;
        if (close_and_emit(s)) return false;
        at = 0;
    } else if (!g_trie[at].has_next) {
        return false;
    }
    s.node = (int16_t)at;
    if (s.t >= g_max) return false;
    if ((s.t & 7) == 0 && time(nullptr) > g_end) {
        g_stop = true;
        return false;
    }
    return true;
}

static void solve(S& s) {
    while (true) {
        if (g_stop.load(std::memory_order_relaxed)) return;
        if (t_def) return;
        if (t_dead && ((++t_cnt & 0xFFFF) == 0) && time(nullptr) > t_dead) { t_def = true; return; }
        if (g_frontier && s.blanks + s.courts >= g_split_seen) {
            g_frontier->push_back(s);
            return;
        }
        int w = s.p;
        if (s.len[w] == 0) return;
        int id = s.h[w][s.head[w]];
        if (s.val[id] == UNKNOWN) {
            if (s.courts < g_courts_total) {
                S c = s;
                c.val[id] = OPEN;
                c.lo[id] = 1;
                c.open_lo[1]++;
                c.courts++;
                if (fits(c)) solve(c);
            }
            if (s.blanks >= g_size - g_courts_total) return;
            s.val[id] = 0;
            s.blanks++;
        }
        s.head[w] = (s.head[w] + 1) & MASK;
        s.len[w]--;
        s.pile[s.np++] = (uint8_t)id;
        if (s.val[id] != 0) {
            s.battle = 1;
            s.cur = (uint8_t)id;
            s.paid = 0;
            s.p ^= 1;
            continue;
        }
        if (!s.battle) {
            s.p ^= 1;
            continue;
        }
        s.paid++;
        int cv = s.val[s.cur];
        if (cv != OPEN) {
            if (s.paid < cv) continue;
            if (!end_trick(s, cv)) return;
            continue;
        }
        int bound = s.lo[s.cur];
        if (s.paid < bound) continue;
        // Paid its bound: the bound goes up, or the trick ends here with this exact rank.
        if (bound < 4) {
            S c = s;
            c.open_lo[bound]--;
            c.open_lo[bound + 1]++;
            c.lo[c.cur] = (uint8_t)(bound + 1);
            if (fits(c)) solve(c);
        }
        if (!g_trie[s.node].court[court_class(bound)]) return;
        s.open_lo[bound]--;
        s.exact[bound]++;
        s.val[s.cur] = (int8_t)bound;
        if (!fits(s)) return;
        if (!end_trick(s, bound)) return;
    }
}

int main(int argc, char** argv) {
    if (argc != 13) {
        fprintf(stderr, "usage: solve_junction SIZE ALPHABET MAX_TRICKS J Q K A THREADS SECONDS OUTPUT MIN_HAND HAND\n");
        return 2;
    }
    g_size = atoi(argv[1]);
    g_min_hand = atoi(argv[11]);
    std::string hand = argv[12];
    g_small = (int)hand.size();
    Node root;
    memset(&root, 0, sizeof(root));
    memset(root.next, -1, sizeof(root.next));
    g_trie.push_back(root);
    std::ifstream alphabet(argv[2]);
    std::string changes, courts;
    int blocks = 0;
    while (alphabet >> changes >> courts) {
        if (changes.size() != courts.size()) {
            fprintf(stderr, "a block has different lengths: %s %s\n", changes.c_str(), courts.c_str());
            return 2;
        }
        add_block(changes, courts);
        blocks++;
    }
    g_max = atoi(argv[3]);
    for (int r = 1; r <= 4; r++) {
        g_counts[r] = atoi(argv[3 + r]);
        g_courts_total += g_counts[r];
    }
    int threads = atoi(argv[8]);
    time_t t0 = time(nullptr);
    g_end = t0 + atoi(argv[9]);
    g_out.open(argv[10]);
    std::vector<S> jobs;
    S s;
    memset(&s, 0, sizeof(s));
    int first = g_size - g_small;
    for (int i = 0; i < first; i++) s.h[0][i] = (uint8_t)i;
    s.len[0] = (uint8_t)first;
    s.len[1] = (uint8_t)g_small;
    for (int i = 0; i < 52; i++) s.val[i] = UNKNOWN;
    for (int i = 0; i < g_small; i++) {
        int id = first + i;
        s.h[1][i] = (uint8_t)id;
        char c = hand[i];
        if (c == '-') {
            s.val[id] = 0;
            s.blanks++;
        } else if (c == 'X') {
            s.val[id] = OPEN;
            s.lo[id] = 1;
            s.open_lo[1]++;
            s.courts++;
        } else {
            int r = c == 'J' ? 1 : c == 'Q' ? 2 : c == 'K' ? 3 : 4;
            s.val[id] = (int8_t)r;
            s.exact[r]++;
            s.courts++;
        }
    }
    s.first_block = 1;
    // Split into jobs at the point where this many cards have been seen.
    g_split_seen = 16;
    g_frontier = &jobs;
    solve(s);
    g_frontier = nullptr;
    long long depth[512] = {};
    for (int i = 0; i < 512; i++) depth[i] = t_depth[i], t_depth[i] = 0;
    printf("blocks %d, trie %zu, jobs %zu\n", blocks, g_trie.size(), jobs.size());
    fflush(stdout);
    long long first_job = getenv("BMN_FIRST_JOB") ? atoll(getenv("BMN_FIRST_JOB")) : 0;
    long long end_job = getenv("BMN_LAST_JOB") ? std::min(atoll(getenv("BMN_LAST_JOB")), (long long)jobs.size()) : (long long)jobs.size();
    // BMN_SPLIT_CHAIN="SEEN1:FILE1;SEEN2:FILE2;..." (solve_junction_c, 2026-11-18): level by level, the jobs listed in FILEk
    // (indices into the previous level) are replaced by their sub-jobs cut where SEENk cards have been seen. The old pair
    // BMN_SPLIT_LIST + BMN_SPLIT_SEEN is the one-level chain.
    std::string chain = getenv("BMN_SPLIT_CHAIN") ? getenv("BMN_SPLIT_CHAIN") : "";
    if (chain.empty() && getenv("BMN_SPLIT_LIST") && getenv("BMN_SPLIT_SEEN"))
        chain = std::string(getenv("BMN_SPLIT_SEEN")) + ":" + getenv("BMN_SPLIT_LIST");
    if (!chain.empty()) {
        size_t pos = 0; int level = 0; long long listed = 0;
        while (pos < chain.size()) {
            size_t semi = chain.find(';', pos);
            std::string part = chain.substr(pos, semi == std::string::npos ? std::string::npos : semi - pos);
            pos = semi == std::string::npos ? chain.size() : semi + 1;
            size_t colon = part.find(':');
            if (colon == std::string::npos) continue;
            g_split_seen = atoi(part.substr(0, colon).c_str());
            std::ifstream lst(part.substr(colon + 1));
            std::vector<S> sub;
            g_frontier = &sub;
            long long jj; listed = 0;
            while (lst >> jj)
                if (jj >= 0 && jj < (long long)jobs.size()) { S c = jobs[jj]; solve(c); listed++; }
            g_frontier = nullptr;
            jobs.swap(sub);
            level++;
            printf("split level %d: %lld jobs -> %zu sub-jobs at %d cards seen\n", level, listed, jobs.size(), g_split_seen);
        }
        printf("split: %lld jobs into %zu sub-jobs at %d cards seen\n", listed, jobs.size(), g_split_seen);
        fflush(stdout);
        first_job = getenv("BMN_FIRST_SUB") ? atoll(getenv("BMN_FIRST_SUB")) : 0;
        end_job = getenv("BMN_LAST_SUB") ? std::min(atoll(getenv("BMN_LAST_SUB")), (long long)jobs.size()) : (long long)jobs.size();
    }
    if (getenv("BMN_JOB_LIMIT")) g_job_limit = atoll(getenv("BMN_JOB_LIMIT"));
    if (g_job_limit > 0) g_deferred = fopen((std::string(argv[10]) + ".deferred").c_str(), "a");
    std::atomic<long long> done{0};
    time_t last = t0;
#pragma omp parallel num_threads(threads)
    {
#pragma omp for schedule(dynamic, 1) nowait
        for (long long j = first_job; j < end_job; j++) {
            S c = jobs[j];
            t_def = false; t_dead = g_job_limit > 0 ? time(nullptr) + g_job_limit : 0;
            solve(c);
            if (t_def && g_deferred) { std::lock_guard<std::mutex> guard(g_lock); fprintf(g_deferred, "%lld\n", j); fflush(g_deferred); }
            long long d = ++done;
            time_t now = time(nullptr);
            if (now - last >= 60) {
                std::lock_guard<std::mutex> guard(g_lock);
                if (now - last >= 60) {
                    last = now;
                    printf("%lld s: jobs done %lld of %zu, hits %lld\n", (long long)(now - t0), d, jobs.size(), g_hits.load());
                    fflush(stdout);
                }
            }
        }
#pragma omp critical
        for (int i = 0; i < 512; i++) depth[i] += t_depth[i];
    }
    printf("%s %lld s: jobs done %lld of %zu, hits %lld\n", g_stop.load() ? "STOPPED at the time limit" : "DONE", (long long)(time(nullptr) - t0), done.load(), jobs.size(), g_hits.load());
    printf("branches reaching each trick:");
    for (int i = 1; i < 512; i++)
        if (depth[i]) printf(" %d:%lld", i, depth[i]);
    printf("\n");
    return 0;
}

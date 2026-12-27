// Finds loops made of blocks, in any order. A block runs from one 2-card hand to the next, and its trick program is taken
// from an alphabet. The start is a small hand J- with the big hand leading, the only 2-card hand any known loop has. A card
// is first only blank or court, and a court's rank is settled when it has been paid as many blanks as its lower bound.
// A branch is dropped when a hand falls below 2 cards, when a 2-card hand comes before a block has ended or with the small
// hand leading, or when a trick leaves the alphabet. Which block is being played follows from the play.
//
// Usage: solve_blocks SIZE ALPHABET MAX_TRICKS J Q K A THREADS SECONDS OUTPUT [MIN_HAND]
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
#include <thread>
#include <chrono>

static const int MASK = 63, UNKNOWN = -1, OPEN = 5;
static const char NAMES[] = "-JQKA";

struct Node {
    int16_t next[2][3];  // winner change, last court J, Q or H
    bool ends, has_next, court[3];
};

static std::vector<Node> g_trie;
static int g_size, g_max, g_counts[5], g_split_seen, g_courts_total, g_min_hand = 0;
static std::ofstream g_out;
static std::mutex g_lock;
static std::atomic<long long> g_hits{0};
static std::atomic<bool> g_stop{false};
static time_t g_end;
static thread_local long long t_depth[512];
// solve_blocks_t (debug copy, 2026-11-08): per-job trace. BMN_TRACE=FILE: every job over 2 s is logged when it ends
// (job, seconds, branches, deepest trick, branches per trick), and every 60 s each thread's running job is logged.
static long long* g_tdepth[64];
static std::atomic<long long> g_tjob[64];
static std::atomic<long long> g_tstart[64];
static FILE* g_trace = nullptr;
// BMN_JOB_LIMIT=SECONDS (2026-11-08): a job still running after SECONDS is given up and its number written to
// OUTPUT.deferred, so one gargantuan job cannot hold a chunk; deferred jobs are run again later without the limit.
static long long g_job_limit = 0;
static FILE* g_deferred = nullptr;
static thread_local bool t_def = false;
static thread_local time_t t_dead = 0;
static thread_local unsigned t_cnt = 0;
static void trace_line(const char* tag, int th, long long job, long long secs, const long long* d) {
    long long tot = 0; int deep = 0;
    for (int i = 0; i < 512; i++) if (d[i]) { tot += d[i]; deep = i; }
    fprintf(g_trace, "%s thread %d job %lld %lld s branches %lld deepest %d |", tag, th, job, secs, tot, deep);
    for (int i = 1; i < 512; i++) if (d[i]) fprintf(g_trace, " %d:%lld", i, d[i]);
    fprintf(g_trace, "\n"); fflush(g_trace);
}
// BMN_JRULE=1: a court answered by a court before any blank is paid is not a Jack. In every known cycle with four courts
// per rank and at least 30 cards each Jack is answered by a blank, so this drops only loops of a kind never seen there.
static bool g_jrule = false;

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
    int first = g_size - 2;
    if (s.len[0] != first || s.len[1] != 2) return false;
    int next[52], rank[52];
    for (int i = 0; i < first; i++) next[i] = s.h[0][(s.head[0] + i) & MASK];
    for (int i = 0; i < 2; i++) next[first + i] = s.h[1][(s.head[1] + i) & MASK];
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
    if (small < 2) return false;
    if (small >= g_min_hand) s.reached = 1;
    if (small == 2) {
        if (!g_trie[at].ends || s.len[win] == 2) return false;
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
            if (g_jrule && s.battle && s.paid == 0) {
                int c = s.cur;
                if (s.val[c] == 1) return;
                if (s.val[c] == OPEN && s.lo[c] == 1) {
                    s.open_lo[1]--;
                    s.open_lo[2]++;
                    s.lo[c] = 2;
                    if (!fits(s)) return;
                }
            }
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
    if (argc != 11 && argc != 12) {
        fprintf(stderr, "usage: solve_blocks SIZE ALPHABET MAX_TRICKS J Q K A THREADS SECONDS OUTPUT [MIN_HAND]\n");
        return 2;
    }
    g_size = atoi(argv[1]);
    g_jrule = getenv("BMN_JRULE") && atoi(getenv("BMN_JRULE")) == 1;
    if (argc == 12) g_min_hand = atoi(argv[11]);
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
    long long first_job = getenv("BMN_FIRST_JOB") ? atoll(getenv("BMN_FIRST_JOB")) : 0;  // resume: the job list is the same for the same arguments
    S s;
    memset(&s, 0, sizeof(s));
    int first = g_size - 2;
    for (int i = 0; i < first; i++) s.h[0][i] = (uint8_t)i;
    s.h[1][0] = (uint8_t)first;
    s.h[1][1] = (uint8_t)(first + 1);
    s.len[0] = (uint8_t)first;
    s.len[1] = 2;
    for (int i = 0; i < 52; i++) s.val[i] = UNKNOWN;
    s.val[first] = 1;
    s.val[first + 1] = 0;
    s.exact[1] = 1;
    s.courts = 1;
    s.blanks = 1;
    s.first_block = 1;
    // Split into jobs at the point where this many cards have been seen.
    g_split_seen = 22;
    g_frontier = &jobs;
    solve(s);
    g_frontier = nullptr;
    long long depth[512] = {};
    for (int i = 0; i < 512; i++) depth[i] = t_depth[i], t_depth[i] = 0;
    printf("blocks %d, trie %zu, jobs %zu\n", blocks, g_trie.size(), jobs.size());
    fflush(stdout);
    // BMN_LAST_JOB: stop before this job, so several processes can share one job list
    long long end_job = getenv("BMN_LAST_JOB") ? std::min(atoll(getenv("BMN_LAST_JOB")), (long long)jobs.size()) : (long long)jobs.size();
    // solve_blocks_s (2026-11-09): BMN_SPLIT_LIST=FILE of job numbers and BMN_SPLIT_SEEN=K: those jobs are replaced by their sub-jobs, cut
    // where K cards have been seen, and only the sub-jobs are run. BMN_FIRST_JOB and BMN_LAST_JOB then count sub-jobs.
    if (getenv("BMN_SPLIT_LIST") && getenv("BMN_SPLIT_SEEN")) {
        std::vector<S> sub;
        std::ifstream lst(getenv("BMN_SPLIT_LIST"));
        g_split_seen = atoi(getenv("BMN_SPLIT_SEEN"));
        g_frontier = &sub;
        long long j, listed = 0;
        while (lst >> j)
            if (j >= 0 && j < (long long)jobs.size()) { S c = jobs[j]; solve(c); listed++; }
        g_frontier = nullptr;
        jobs.swap(sub);
        printf("split: %lld jobs into %zu sub-jobs at %d cards seen\n", listed, jobs.size(), g_split_seen);
        fflush(stdout);
        first_job = getenv("BMN_FIRST_SUB") ? atoll(getenv("BMN_FIRST_SUB")) : 0;
        end_job = getenv("BMN_LAST_SUB") ? std::min(atoll(getenv("BMN_LAST_SUB")), (long long)jobs.size()) : (long long)jobs.size();
    }
    std::atomic<long long> done{0};
    time_t last = t0;
    // without BMN_TRACE the trace goes next to the output file (OUTPUT.trace), so callers need no change
    if (getenv("BMN_JOB_LIMIT")) g_job_limit = atoll(getenv("BMN_JOB_LIMIT"));
    if (g_job_limit > 0) g_deferred = fopen((std::string(argv[10]) + ".deferred").c_str(), "a");
    g_trace = fopen(getenv("BMN_TRACE") ? getenv("BMN_TRACE") : (std::string(argv[10]) + ".trace").c_str(), "w");
    for (int i = 0; i < 64; i++) g_tjob[i] = -1;
    std::atomic<bool> all_done{false};
    std::thread mon([&] {
        while (g_trace && !all_done) {
            for (int k = 0; k < 600 && !all_done; k++) std::this_thread::sleep_for(std::chrono::milliseconds(100));
            if (all_done) break;
            std::lock_guard<std::mutex> guard(g_lock);
            for (int i = 0; i < threads && i < 64; i++) {
                long long j = g_tjob[i];
                if (j >= 0 && g_tdepth[i]) trace_line("RUNNING", i, j, (long long)time(nullptr) - g_tstart[i], g_tdepth[i]);
            }
        }
    });
#pragma omp parallel num_threads(threads)
    {
#pragma omp for schedule(dynamic, 1) nowait
        for (long long j = first_job; j < end_job; j++) {
            S c = jobs[j];
            int th = omp_get_thread_num();
            long long saved[512];
            memcpy(saved, t_depth, sizeof(saved)); memset(t_depth, 0, sizeof(t_depth));
            if (th < 64) { g_tdepth[th] = t_depth; g_tstart[th] = (long long)time(nullptr); g_tjob[th] = j; }
            t_def = false; t_dead = g_job_limit > 0 ? time(nullptr) + g_job_limit : 0;
            solve(c);
            if (th < 64) {
                long long secs = (long long)time(nullptr) - g_tstart[th];
                std::lock_guard<std::mutex> guard(g_lock);
                g_tjob[th] = -1;
                if (t_def) {
                    if (g_trace) trace_line("DEFERRED", th, j, secs, t_depth);
                    if (g_deferred) { fprintf(g_deferred, "%lld\n", j); fflush(g_deferred); }
                } else if (g_trace && secs >= 2) trace_line("DONE", th, j, secs, t_depth);
            }
            for (int i = 0; i < 512; i++) t_depth[i] += saved[i];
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
    all_done = true; mon.join();
    printf("%s %lld s: jobs done %lld of %zu, hits %lld\n", g_stop.load() ? "STOPPED at the time limit" : "DONE", (long long)(time(nullptr) - t0), done.load(), jobs.size(), g_hits.load());
    printf("branches reaching each trick:");
    for (int i = 1; i < 512; i++)
        if (depth[i]) printf(" %d:%lld", i, depth[i]);
    printf("\n");
    return 0;
}

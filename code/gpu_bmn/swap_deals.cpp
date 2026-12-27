// Plays every deal that differs from a given deal by up to K swaps of two cards, and keeps those that repeat.
//
// Usage: swap_deals DEALS K THREADS SECONDS OUTPUT
//   DEALS   deals handA/handB, one per line
//   K       most swaps; each swap exchanges two places holding different ranks
// A deal counts as infinite when a position at a trick boundary comes back, tested with Brent's method.
// Output: deal, swaps, turns before the check stopped. Games over 100,000 tricks are written with swaps as -1 to check.
#include <omp.h>

#include <algorithm>
#include <atomic>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <ctime>
#include <fstream>
#include <mutex>
#include <set>
#include <string>
#include <vector>

static const int MAX_TRICKS = 100000;
static std::atomic<bool> g_stop{false};
static time_t g_end;
static std::mutex g_lock;
static std::set<std::string> g_found;
static std::ofstream g_out;
static std::atomic<long long> g_games{0};

struct P {
    unsigned char h[2][104];
    int head[2], len[2], mover;
};

static inline int pen(char c) { return c == 'J' ? 1 : c == 'Q' ? 2 : c == 'K' ? 3 : c == 'A' ? 4 : 0; }

static bool same(const P& x, const P& y) {
    if (x.len[0] != y.len[0] || x.len[1] != y.len[1] || x.mover != y.mover) return false;
    for (int w = 0; w < 2; w++)
        for (int i = 0; i < x.len[w]; i++)
            if (x.h[w][(x.head[w] + i) % 104] != y.h[w][(y.head[w] + i) % 104]) return false;
    return true;
}

static inline bool trick(P& s) {
    unsigned char pile[104];
    int np = 0, q = s.mover, to = 1;
    bool battle = false;
    while (to > 0) {
        if (s.len[q] == 0) return false;
        unsigned char c = s.h[q][s.head[q]];
        s.head[q] = (s.head[q] + 1) % 104;
        s.len[q]--;
        pile[np++] = c;
        if (c) {
            battle = true;
            to = c;
            q ^= 1;
        } else if (battle) {
            to--;
        } else {
            q ^= 1;
        }
    }
    q ^= 1;
    for (int i = 0; i < np; i++) s.h[q][(s.head[q] + s.len[q] + i) % 104] = pile[i];
    s.len[q] += np;
    s.mover = q;
    return true;
}

// 1 infinite, 0 finite, -1 not settled
static int play(const char* d, int half, int n) {
    P s;
    s.head[0] = s.head[1] = 0;
    s.len[0] = half;
    s.len[1] = n - half;
    s.mover = 0;
    for (int i = 0; i < half; i++) s.h[0][i] = (unsigned char)pen(d[i]);
    for (int i = half; i < n; i++) s.h[1][i - half] = (unsigned char)pen(d[i]);
    P saved = s;
    int power = 1, lam = 0;
    for (int t = 0; t < MAX_TRICKS; t++) {
        if (!trick(s)) return 0;
        lam++;
        if (same(s, saved)) return 1;
        if (lam == power) {
            saved = s;
            power *= 2;
            lam = 0;
        }
    }
    return -1;
}

static void record(const char* d, int half, int n, int swaps) {
    std::string a(d, half), b(d + half, n - half);
    std::string deal = a + "/" + b;
    std::lock_guard<std::mutex> guard(g_lock);
    if (g_found.insert(deal).second) {
        g_out << deal << " " << swaps << "\n";
        g_out.flush();
    }
}

static void search(char* d, int half, int n, int first, int left, int done) {
    for (int i = first; i < n && !g_stop.load(std::memory_order_relaxed); i++) {
        if (i == first && (g_games.load(std::memory_order_relaxed) & 4095) == 0 && time(nullptr) > g_end) g_stop = true;
        for (int j = i + 1; j < n; j++) {
            if (d[i] == d[j]) continue;
            std::swap(d[i], d[j]);
            g_games.fetch_add(1, std::memory_order_relaxed);
            int r = play(d, half, n);
            if (r != 0) record(d, half, n, r > 0 ? done + 1 : -1);
            if (left > 1) search(d, half, n, i + 1, left - 1, done + 1);
            std::swap(d[i], d[j]);
        }
    }
}

int main(int argc, char** argv) {
    if (argc != 6) {
        fprintf(stderr, "usage: swap_deals DEALS K THREADS SECONDS OUTPUT\n");
        return 2;
    }
    std::vector<std::string> deals;
    std::ifstream in(argv[1]);
    std::string line;
    while (std::getline(in, line))
        if (!line.empty() && line[0] != '#') deals.push_back(line);
    int k = atoi(argv[2]), threads = atoi(argv[3]);
    time_t t0 = time(nullptr);
    g_end = t0 + atoi(argv[4]);
    g_out.open(argv[5]);
    // One job per deal and first swap.
    struct Job {
        int deal, i, j;
    };
    std::vector<Job> jobs;
    for (int x = 0; x < (int)deals.size(); x++) {
        std::string d = deals[x];
        d.erase(d.find('/'), 1);
        for (int i = 0; i < (int)d.size(); i++)
            for (int j = i + 1; j < (int)d.size(); j++)
                if (d[i] != d[j]) jobs.push_back({x, i, j});
    }
    long long done = 0;
    time_t last = t0;
#pragma omp parallel for schedule(dynamic, 1) num_threads(threads)
    for (long long q = 0; q < (long long)jobs.size(); q++) {
        if (g_stop.load(std::memory_order_relaxed)) continue;
        std::string d = deals[jobs[q].deal];
        size_t cut = d.find('/');
        d.erase(cut, 1);
        int n = (int)d.size(), half = (int)cut;
        std::swap(d[jobs[q].i], d[jobs[q].j]);
        g_games++;
        int r = play(d.data(), half, n);
        if (r != 0) record(d.data(), half, n, r > 0 ? 1 : -1);
        if (k > 1) search(d.data(), half, n, jobs[q].i + 1, k - 1, 1);
        if (time(nullptr) > g_end) g_stop = true;
#pragma omp critical
        {
            done++;
            time_t now = time(nullptr);
            if (now - last >= 60) {
                last = now;
                printf("%lld s: first swaps %lld of %zu, games %lld, kept %zu\n", (long long)(now - t0), done, jobs.size(), g_games.load(), g_found.size());
                fflush(stdout);
            }
        }
    }
    printf("%s %lld s: first swaps %lld of %zu, games %lld, kept %zu\n", g_stop.load() ? "STOPPED at the time limit" : "DONE", (long long)(time(nullptr) - t0), done, jobs.size(), g_games.load(), g_found.size());
    return 0;
}

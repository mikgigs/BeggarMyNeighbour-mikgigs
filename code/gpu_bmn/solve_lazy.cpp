// Finds positions from a trick program, deciding as little as possible about each card. A card is first only blank or
// court. A court's rank is settled when it has been paid as many blanks as its lower bound: either the trick ends there
// and the rank is exact, or the bound goes up. A branch is dropped on the wrong winner change or the wrong last court.
//
// Usage: solve_lazy SIZE SMALL CHANGES COURTS MAX_TRICKS J Q K A THREADS SECONDS OUTPUT [ROTATION MOVER]
//   SMALL      cards in the second hand at the start
//   CHANGES    one cyclic repeat of the winner changes
//   COURTS     last court of each trick: J, Q, H (K or A) or * for any, same length as CHANGES
//   MAX_TRICKS drop a branch that has not come back to its start after this many tricks
//   J Q K A    how many of each rank; the rest are blanks
//   ROTATION MOVER  try only this start; without them all rotations and both first movers are tried
// A rank that the game never settled is free above its bound, so one deck is written per class.
// Output: handA/handB mover tricks rotation. Prints the number of branches alive at each trick when it ends.
#include <omp.h>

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

static int g_size, g_small, g_unit, g_max, g_counts[5], g_split_seen, g_courts_total;
static std::string g_changes, g_courts;
static std::ofstream g_out;
static std::mutex g_lock;
static std::atomic<long long> g_hits{0};
static std::atomic<bool> g_stop{false};
static time_t g_end;
static thread_local long long t_depth[512];

struct S {
    uint8_t h[2][64];
    uint8_t head[2], len[2];
    int8_t val[52];  // UNKNOWN, 0 blank, 1 to 4 exact, OPEN a court with lower bound in lo
    uint8_t lo[52];
    uint8_t exact[5], open_lo[5];
    uint8_t pile[60];
    uint8_t np, p, battle, paid, cur, winner, start_p, rot, blanks, courts;
    int16_t t;
};

static std::vector<S>* g_frontier = nullptr;

static inline bool court_ok(char want, int last) {
    if (want == '*') return true;
    if (want == 'J') return last == 1;
    if (want == 'Q') return last == 2;
    if (want == 'H') return last >= 3;
    return false;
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
    if (s.blanks + s.courts != g_size || s.p != s.start_p) return false;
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
    g_out << a << "/" << b << " " << (int)s.start_p << " " << s.t << " " << (int)s.rot << "\n";
    g_out.flush();
    g_hits++;
    return true;
}

// Ends the trick. False when the branch is finished.
static inline bool end_trick(S& s) {
    int win = s.p ^ 1;
    int idx = (s.rot + s.t) % g_unit;
    if ((g_changes[idx] == '1') != (win != s.winner)) return false;
    int tail = (s.head[win] + s.len[win]) & MASK;
    for (int i = 0; i < s.np; i++) s.h[win][(tail + i) & MASK] = s.pile[i];
    s.len[win] = (uint8_t)(s.len[win] + s.np);
    s.np = 0;
    s.p = (uint8_t)win;
    s.winner = (uint8_t)win;
    s.battle = 0;
    s.t++;
    t_depth[s.t < 512 ? s.t : 511]++;
    if (s.t % g_unit == 0 && close_and_emit(s)) return false;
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
        char want = g_courts[(s.rot + s.t) % g_unit];
        int cv = s.val[s.cur];
        if (cv != OPEN) {
            if (s.paid < cv) continue;
            if (!court_ok(want, cv)) return;
            if (!end_trick(s)) return;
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
        if (!court_ok(want, bound)) return;
        s.open_lo[bound]--;
        s.exact[bound]++;
        s.val[s.cur] = (int8_t)bound;
        if (!fits(s)) return;
        if (!end_trick(s)) return;
    }
}

int main(int argc, char** argv) {
    if (argc != 13 && argc != 15) {
        fprintf(stderr, "usage: solve_lazy SIZE SMALL CHANGES COURTS MAX_TRICKS J Q K A THREADS SECONDS OUTPUT [ROTATION MOVER]\n");
        return 2;
    }
    g_size = atoi(argv[1]);
    g_small = atoi(argv[2]);
    g_changes = argv[3];
    g_courts = argv[4];
    g_max = atoi(argv[5]);
    g_counts[0] = 0;
    for (int r = 1; r <= 4; r++) {
        g_counts[r] = atoi(argv[5 + r]);
        g_courts_total += g_counts[r];
    }
    int threads = atoi(argv[10]);
    time_t t0 = time(nullptr);
    g_end = t0 + atoi(argv[11]);
    g_out.open(argv[12]);
    g_unit = (int)g_changes.size();
    if ((int)g_courts.size() != g_unit) {
        fprintf(stderr, "COURTS and CHANGES must have the same length\n");
        return 2;
    }
    std::vector<S> starts, jobs;
    for (int rot = 0; rot < g_unit; rot++)
        for (int mover = 0; mover < 2; mover++) {
            if (argc == 15 && (rot != atoi(argv[13]) || mover != atoi(argv[14]))) continue;
            S s;
            memset(&s, 0, sizeof(s));
            int first = g_size - g_small;
            for (int i = 0; i < first; i++) s.h[0][i] = (uint8_t)i;
            for (int i = 0; i < g_small; i++) s.h[1][i] = (uint8_t)(first + i);
            s.len[0] = (uint8_t)first;
            s.len[1] = (uint8_t)g_small;
            for (int i = 0; i < 52; i++) s.val[i] = UNKNOWN;
            s.p = s.start_p = s.winner = (uint8_t)mover;
            s.rot = (uint8_t)rot;
            starts.push_back(s);
        }
    // Split into jobs at the point where this many cards have been seen.
    g_split_seen = 14;
    g_frontier = &jobs;
    for (S& s : starts) solve(s);
    g_frontier = nullptr;
    long long depth[512] = {};
    for (int i = 0; i < 512; i++) depth[i] = t_depth[i], t_depth[i] = 0;
    printf("jobs %zu\n", jobs.size());
    fflush(stdout);
    std::atomic<long long> done{0};
    time_t last = t0;
#pragma omp parallel num_threads(threads)
    {
#pragma omp for schedule(dynamic, 1) nowait
        for (long long j = 0; j < (long long)jobs.size(); j++) {
            S s = jobs[j];
            solve(s);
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

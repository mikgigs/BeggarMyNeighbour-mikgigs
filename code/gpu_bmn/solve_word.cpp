// Finds positions from a trick program instead of enumerating decks: cards are chosen only when first played, and a
// branch is dropped as soon as a trick has the wrong winner change or the wrong last court.
//
// Usage: solve_word SIZE SMALL CHANGES COURTS MAX_TRICKS J Q K A THREADS SECONDS OUTPUT
//   SMALL      cards in the second hand at the start
//   CHANGES    one cyclic repeat of the winner changes, e.g. 0011001111
//   COURTS     last court of each trick: J, Q, H (K or A) or * for any, same length as CHANGES
//   MAX_TRICKS drop a branch that has not come back to its start after this many tricks
//   J Q K A    how many of each rank; the rest are blanks
//              A negative Q means X mode for words whose tricks all end on a Jack: Q, K and A are one rank X, and an X
//              paid a second blank is marked as K or A, since a Queen would have ended the trick there. An X paid a
//              third blank is dropped, so this covers level 2. Q then gives -(number of X), K the number of K or A.
// All rotations and both first movers are tried. Output: handA/handB mover tricks rotation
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

static const int MASK = 63;
static const int PEN[5] = {0, 1, 2, 3, 4};
static const char NAMES[] = "-JQKA";

static int g_size, g_small, g_unit, g_max;
static std::string g_changes, g_courts;
static std::ofstream g_out;
static std::mutex g_lock;
static std::atomic<long long> g_nodes{0}, g_hits{0};
static std::atomic<bool> g_stop{false};
static bool g_xmode = false;
static int g_high = 0;
static time_t g_end;

struct S {
    uint8_t h[2][64];
    uint8_t head[2], len[2];
    int8_t val[52];
    uint8_t cnt[5];
    uint8_t pile[60];
    uint8_t np, p, battle, to, last, winner, start_p, rot;
    int t;
    int free_cards;
    uint8_t forced[52];
    uint8_t paid, last_id, nforced;
};

static inline bool court_ok(char want, int last) {
    if (want == '*') return true;
    if (want == 'J') return last == 1;
    if (want == 'Q') return last == 2;
    if (want == 'H') return last == 3 || last == 4;
    return false;
}

static void emit(const S& s0) {
    S s = s0;
    std::string a, b;
    int first = g_size - g_small;
    if (g_xmode) {
        // The cards may have changed places though the X pattern came back. A card follows the role of the card it
        // replaced, so a mark spreads along each orbit of this permutation.
        int next[52];
        for (int i = 0; i < first; i++) next[i] = s.h[0][(s.head[0] + i) & MASK];
        for (int i = 0; i < g_small; i++) next[first + i] = s.h[1][(s.head[1] + i) & MASK];
        for (int i = 0; i < g_size; i++) {
            if (!s.forced[i]) continue;
            for (int j = next[i]; j != i; j = next[j]) s.forced[j] = 1;
        }
        int marked = 0;
        for (int i = 0; i < g_size; i++) marked += s.forced[i];
        if (marked > g_high) return;
    }
    // In X mode the marked cards are K, and of the others the Queens come first; any such choice gives the same game.
    int queens = 0;
    for (int i = 0; i < g_size; i++)
        if (s.val[i] == 2) queens++;
    queens -= g_high;
    auto name = [&](int i) {
        if (g_xmode && s.val[i] == 2) {
            if (s.forced[i] || queens <= 0) return 'K';
            queens--;
            return 'Q';
        }
        return NAMES[s.val[i]];
    };
    for (int i = 0; i < first; i++) a += name(i);
    for (int i = first; i < g_size; i++) b += name(i);
    std::lock_guard<std::mutex> guard(g_lock);
    g_out << a << "/" << b << " " << (int)s.start_p << " " << s.t << " " << (int)s.rot << "\n";
    g_out.flush();
    g_hits++;
}

// True when every card is known and the hands hold the starting values again.
static inline bool closed(const S& s) {
    if (s.free_cards != 0 || s.p != s.start_p) return false;
    int first = g_size - g_small;
    if (s.len[0] != first || s.len[1] != g_small) return false;
    for (int i = 0; i < first; i++)
        if (s.val[s.h[0][(s.head[0] + i) & MASK]] != s.val[i]) return false;
    for (int i = 0; i < g_small; i++)
        if (s.val[s.h[1][(s.head[1] + i) & MASK]] != s.val[first + i]) return false;
    return true;
}

static void solve(S& s) {
    while (true) {
        if (g_stop.load(std::memory_order_relaxed)) return;
        if (s.len[s.p] == 0) return;
        int w = s.p;
        int id = s.h[w][s.head[w]];
        s.head[w] = (s.head[w] + 1) & MASK;
        s.len[w]--;
        int v = s.val[id];
        if (v < 0) {
            g_nodes.fetch_add(1, std::memory_order_relaxed);
            // Branch on every rank still available; the last one reuses this frame.
            int last_rank = -1;
            for (int r = 0; r < 5; r++)
                if (s.cnt[r]) last_rank = r;
            for (int r = 0; r < last_rank; r++) {
                if (!s.cnt[r]) continue;
                S c = s;
                c.val[id] = (int8_t)r;
                c.cnt[r]--;
                c.free_cards--;
                c.head[w] = (c.head[w] - 1) & MASK;
                c.len[w]++;
                solve(c);
            }
            s.val[id] = (int8_t)last_rank;
            s.cnt[last_rank]--;
            s.free_cards--;
            v = last_rank;
        }
        s.pile[s.np++] = (uint8_t)id;
        if (v == 0) {
            if (!s.battle) {
                s.p ^= 1;
            } else if (g_xmode && s.last == 2) {
                s.paid++;
                if (s.paid == 3) return;
                if (s.paid == 2 && !s.forced[s.last_id]) {
                    s.forced[s.last_id] = 1;
                    if (++s.nforced > g_high) return;
                }
            } else {
                s.to--;
            }
        } else {
            s.battle = 1;
            s.to = (uint8_t)PEN[v];
            s.last = (uint8_t)v;
            s.last_id = (uint8_t)id;
            s.paid = 0;
            s.p ^= 1;
        }
        if (s.to == 0) {
            int win = s.p ^ 1;
            int idx = (s.rot + s.t) % g_unit;
            if ((g_changes[idx] == '1') != (win != s.winner)) return;
            if (!court_ok(g_courts[idx], s.last)) return;
            int tail = (s.head[win] + s.len[win]) & MASK;
            for (int i = 0; i < s.np; i++) s.h[win][(tail + i) & MASK] = s.pile[i];
            s.len[win] = (uint8_t)(s.len[win] + s.np);
            s.np = 0;
            s.p = (uint8_t)win;
            s.winner = (uint8_t)win;
            s.battle = 0;
            s.to = 1;
            s.last = 0;
            s.t++;
            if (s.t % g_unit == 0 && closed(s)) {
                emit(s);
                return;
            }
            if (s.t >= g_max) return;
            if (time(nullptr) > g_end) {
                g_stop = true;
                return;
            }
        }
    }
}

int main(int argc, char** argv) {
    if (argc != 13) {
        fprintf(stderr, "usage: solve_word SIZE SMALL CHANGES COURTS MAX_TRICKS J Q K A THREADS SECONDS OUTPUT\n");
        return 2;
    }
    g_size = atoi(argv[1]);
    g_small = atoi(argv[2]);
    g_changes = argv[3];
    g_courts = argv[4];
    g_max = atoi(argv[5]);
    int counts[5] = {0, atoi(argv[6]), atoi(argv[7]), atoi(argv[8]), atoi(argv[9])};
    if (counts[2] < 0) {
        g_xmode = true;
        g_high = counts[3];
        counts[2] = -counts[2];
        counts[3] = 0;
    }
    counts[0] = g_size - counts[1] - counts[2] - counts[3] - counts[4];
    int threads = atoi(argv[10]);
    g_end = time(nullptr) + atoi(argv[11]);
    g_out.open(argv[12]);
    g_unit = (int)g_changes.size();
    if ((int)g_courts.size() != g_unit) {
        fprintf(stderr, "COURTS and CHANGES must have the same length\n");
        return 2;
    }
    time_t t0 = time(nullptr);
#pragma omp parallel for schedule(dynamic, 1) num_threads(threads)
    for (int job = 0; job < g_unit * 2; job++) {
        {
            int rot = job / 2, mover = job % 2;
            S s;
            memset(&s, 0, sizeof(s));
            int first = g_size - g_small;
            for (int i = 0; i < first; i++) s.h[0][i] = (uint8_t)i;
            for (int i = 0; i < g_small; i++) s.h[1][i] = (uint8_t)(first + i);
            s.len[0] = (uint8_t)first;
            s.len[1] = (uint8_t)g_small;
            for (int i = 0; i < 52; i++) s.val[i] = -1;
            for (int r = 0; r < 5; r++) s.cnt[r] = (uint8_t)counts[r];
            s.free_cards = g_size;
            s.p = s.start_p = s.winner = (uint8_t)mover;
            s.to = 1;
            s.rot = (uint8_t)rot;
            solve(s);
        }
    }
    printf("%s %lld s: choices %lld, hits %lld\n", g_stop.load() ? "STOPPED at the time limit" : "DONE", (long long)(time(nullptr) - t0), g_nodes.load(), g_hits.load());
    return 0;
}

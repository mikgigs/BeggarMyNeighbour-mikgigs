// CPU search: stretch smaller infinite loops to a larger size by inserting blanks as long runs.
//
// Usage: lift_cycles INPUT TARGET MAX_RUNS THREADS OUTPUT
// INPUT lines: size handA handB mover. For each line, every way of adding TARGET-size blanks as at most MAX_RUNS runs
// is played. Output has one line per distinct cycle found:
//   canonicalA/canonicalB tricks source_size startA/startB mover
#include <windows.h>
#include <omp.h>

#include <atomic>
#include <cstdint>
#include <cstdio>
#include <cstring>
#include <fstream>
#include <iostream>
#include <mutex>
#include <set>
#include <sstream>
#include <string>
#include <vector>

static const int MASK = 127;
static const int MAX_TRICKS = 20000;

struct Game {
    uint8_t h[2][128];
    int head[2], len[2];
    int p;
};

static inline int code(char c) {
    switch (c) {
        case '-': return 0;
        case 'J': return 1;
        case 'Q': return 2;
        case 'K': return 3;
        default: return 4;
    }
}

static void load(Game& g, const std::string& a, const std::string& b, int p) {
    g.head[0] = g.head[1] = 0;
    g.len[0] = (int)a.size();
    g.len[1] = (int)b.size();
    for (int i = 0; i < g.len[0]; i++) g.h[0][i] = (uint8_t)code(a[i]);
    for (int i = 0; i < g.len[1]; i++) g.h[1][i] = (uint8_t)code(b[i]);
    g.p = p;
}

// Plays one trick; returns the cards played.
static inline int trick(Game& g) {
    uint8_t pile[64];
    int n = 0, p = g.p, to_play = 1;
    bool battle = false;
    while (to_play > 0) {
        if (g.len[p] == 0) break;
        uint8_t c = g.h[p][g.head[p]];
        g.head[p] = (g.head[p] + 1) & MASK;
        g.len[p]--;
        pile[n++] = c;
        if (c == 0) {
            if (battle) to_play--;
            else p ^= 1;
        } else {
            battle = true;
            to_play = c;
            p ^= 1;
        }
    }
    p ^= 1;
    int t = (g.head[p] + g.len[p]) & MASK;
    for (int i = 0; i < n; i++) g.h[p][(t + i) & MASK] = pile[i];
    g.len[p] += n;
    g.p = p;
    return n;
}

struct Snap {
    uint8_t c[2][64];
    int len[2], p;
};

static inline void snap(const Game& g, Snap& s) {
    s.len[0] = g.len[0];
    s.len[1] = g.len[1];
    s.p = g.p;
    for (int w = 0; w < 2; w++)
        for (int i = 0; i < g.len[w]; i++) s.c[w][i] = g.h[w][(g.head[w] + i) & MASK];
}

static inline bool same(const Game& g, const Snap& s) {
    if (g.p != s.p || g.len[0] != s.len[0] || g.len[1] != s.len[1]) return false;
    for (int w = 0; w < 2; w++)
        for (int i = 0; i < g.len[w]; i++)
            if (s.c[w][i] != g.h[w][(g.head[w] + i) & MASK]) return false;
    return true;
}

// 0 finite, 1 loop, 2 reached the trick limit.
static inline int play(Game& g, int& period, long& cards) {
    Snap s;
    snap(g, s);
    long power = 1, lam = 0;
    cards = 0;
    for (int t = 0; t < MAX_TRICKS; t++) {
        if (g.len[0] == 0 || g.len[1] == 0) return 0;
        cards += trick(g);
        lam++;
        if (same(g, s)) {
            period = (int)lam;
            return 1;
        }
        if (lam == power) {
            snap(g, s);
            power *= 2;
            lam = 0;
        }
    }
    return 2;
}

static std::string text(const Game& g, int w) {
    static const char* names = "-JQKA";
    std::string out;
    for (int i = 0; i < g.len[w]; i++) out += names[g.h[w][(g.head[w] + i) & MASK]];
    return out;
}

// Smallest state of the cycle with the mover's hand first, K and A treated alike.
static std::string canonical(Game g, int period) {
    std::string best;
    for (int i = 0; i < period; i++) {
        std::string s = text(g, g.p) + "/" + text(g, g.p ^ 1);
        for (auto& c : s)
            if (c == 'K' || c == 'A') c = 'H';
        if (best.empty() || s < best) best = s;
        trick(g);
    }
    return best;
}

struct Item {
    int size, p;
    std::string a, b;
};

struct Slot {
    int w, at;
};

static std::vector<Slot> slots_of(const Item& it) {
    std::vector<Slot> out;
    const std::string* hands[2] = {&it.a, &it.b};
    for (int w = 0; w < 2; w++)
        for (int i = 0; i <= (int)hands[w]->size(); i++)
            if (i == 0 || (*hands[w])[i - 1] != '-') out.push_back({w, i});
    return out;
}

int main(int argc, char** argv) {
    if (argc != 6) {
        std::cerr << "usage: lift_cycles INPUT TARGET MAX_RUNS THREADS OUTPUT\n";
        return 2;
    }
    SetPriorityClass(GetCurrentProcess(), BELOW_NORMAL_PRIORITY_CLASS);
    int target = atoi(argv[2]), max_runs = atoi(argv[3]), threads = atoi(argv[4]);
    std::vector<Item> items;
    {
        std::ifstream in(argv[1]);
        Item it;
        while (in >> it.size >> it.a >> it.b >> it.p)
            if (it.size < target) items.push_back(it);
    }
    std::ofstream out(argv[5]);
    std::mutex lock;
    std::set<std::string> found;
    std::atomic<long long> games{0}, hits{0}, limit{0};
    std::atomic<long> done{0}, longest{0};
    std::string longest_start;
    DWORD t0 = GetTickCount();
    DWORD last = t0;
    std::cout << "loops " << items.size() << " target " << target << " runs up to " << max_runs << "\n" << std::flush;

#pragma omp parallel for schedule(dynamic, 1) num_threads(threads)
    for (int idx = 0; idx < (int)items.size(); idx++) {
        const Item& it = items[idx];
        int d = target - it.size;
        std::vector<Slot> sl = slots_of(it);
        int m = (int)sl.size();
        long long my_games = 0, my_hits = 0, my_limit = 0;

        auto run = [&](const int* pick, const int* len, int r) {
            std::string hand[2] = {it.a, it.b};
            for (int k = r - 1; k >= 0; k--) {  // back to front keeps the earlier positions valid
                const Slot& s = sl[pick[k]];
                hand[s.w].insert((size_t)s.at, (size_t)len[k], '-');
            }
            Game g;
            load(g, hand[0], hand[1], it.p);
            int period = 0;
            long cards = 0;
            int res = play(g, period, cards);
            my_games++;
            if (res == 1) {
                my_hits++;
                std::string key = canonical(g, period);
                std::lock_guard<std::mutex> guard(lock);
                if (found.insert(key).second) {
                    out << key << " " << period << " " << it.size << " " << hand[0] << "/" << hand[1] << " " << it.p << "\n";
                    out.flush();
                }
            } else if (res == 2) {
                my_limit++;
            } else if (cards > longest.load()) {
                std::lock_guard<std::mutex> guard(lock);
                if (cards > longest.load()) {
                    longest = cards;
                    longest_start = hand[0] + "/" + hand[1] + " " + std::to_string(it.p);
                }
            }
        };

        int pick[4], len[4];
        // one run
        if (max_runs >= 1) {
            for (int i = 0; i < m; i++) {
                pick[0] = i;
                len[0] = d;
                run(pick, len, 1);
            }
        }
        // two runs
        if (max_runs >= 2 && d >= 2) {
            for (int i = 0; i < m; i++)
                for (int j = i + 1; j < m; j++)
                    for (int x = 1; x < d; x++) {
                        pick[0] = i;
                        pick[1] = j;
                        len[0] = x;
                        len[1] = d - x;
                        run(pick, len, 2);
                    }
        }
        // three runs
        if (max_runs >= 3 && d >= 3) {
            for (int i = 0; i < m; i++)
                for (int j = i + 1; j < m; j++)
                    for (int k = j + 1; k < m; k++)
                        for (int x = 1; x < d - 1; x++)
                            for (int y = 1; y < d - x; y++) {
                                pick[0] = i;
                                pick[1] = j;
                                pick[2] = k;
                                len[0] = x;
                                len[1] = y;
                                len[2] = d - x - y;
                                run(pick, len, 3);
                            }
        }
        games += my_games;
        hits += my_hits;
        limit += my_limit;
        long now_done = ++done;
        DWORD now = GetTickCount();
        if (now - last > 30000 || now_done == (long)items.size()) {
            std::lock_guard<std::mutex> guard(lock);
            if (now - last > 30000 || now_done == (long)items.size()) {
                last = now;
                double secs = (now - t0) / 1000.0;
                std::cout << (long)secs << " s: loops " << now_done << "/" << items.size() << " games " << games.load() << " = "
                          << (long long)(games.load() / (secs > 0 ? secs : 1)) << "/s hits " << hits.load() << " cycles " << found.size()
                          << " limit " << limit.load() << " longest " << longest.load() << "\n"
                          << std::flush;
            }
        }
    }
    double secs = (GetTickCount() - t0) / 1000.0;
    std::cout << "DONE " << (long)secs << " s: games " << games.load() << " hits " << hits.load() << " cycles " << found.size() << " limit " << limit.load()
              << " longest finite " << longest.load() << " cards from " << longest_start << "\n";
    return 0;
}

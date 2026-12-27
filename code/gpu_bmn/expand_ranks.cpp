// For each deal, tries every way to place its Queens, Kings and Aces on the same places, and keeps those that repeat.
//
// Usage: expand_ranks DEALS OUTPUT THREADS
//   DEALS  deals handA/handB, one per line; lines starting with # are skipped. Each has c Queens, c Kings and c Aces.
// A deal counts as infinite when a position at a trick boundary comes back, tested with Brent's method.
#include <omp.h>

#include <algorithm>
#include <cstdio>
#include <cstring>
#include <fstream>
#include <mutex>
#include <set>
#include <string>
#include <vector>

static const int MAX_TRICKS = 2000000;

struct P {
    unsigned char a[104], b[104];
    int ha, hb, la, lb, mover;
};

static inline int pen(char c) { return c == 'J' ? 1 : c == 'Q' ? 2 : c == 'K' ? 3 : c == 'A' ? 4 : 0; }

static bool same(const P& x, const P& y) {
    if (x.la != y.la || x.lb != y.lb || x.mover != y.mover) return false;
    for (int i = 0; i < x.la; i++)
        if (x.a[(x.ha + i) % 104] != y.a[(y.ha + i) % 104]) return false;
    for (int i = 0; i < x.lb; i++)
        if (x.b[(x.hb + i) % 104] != y.b[(y.hb + i) % 104]) return false;
    return true;
}

// Plays one trick. False when a hand ran out.
static inline bool trick(P& s) {
    unsigned char pile[104];
    int np = 0, q = s.mover, to = 1;
    bool battle = false;
    while (to > 0) {
        unsigned char* h = q ? s.b : s.a;
        int& head = q ? s.hb : s.ha;
        int& len = q ? s.lb : s.la;
        if (len == 0) return false;
        unsigned char c = h[head];
        head = (head + 1) % 104;
        len--;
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
    unsigned char* h = q ? s.b : s.a;
    int& head = q ? s.hb : s.ha;
    int& len = q ? s.lb : s.la;
    for (int i = 0; i < np; i++) h[(head + len + i) % 104] = pile[i];
    len += np;
    s.mover = q;
    return true;
}

static bool infinite(const std::string& x, const std::string& y) {
    P s;
    memset(&s, 0, sizeof(s));
    for (size_t i = 0; i < x.size(); i++) s.a[i] = (unsigned char)pen(x[i]);
    for (size_t i = 0; i < y.size(); i++) s.b[i] = (unsigned char)pen(y[i]);
    s.la = (int)x.size();
    s.lb = (int)y.size();
    P saved = s;
    int power = 1, lam = 0;
    for (int t = 0; t < MAX_TRICKS; t++) {
        if (!trick(s)) return false;
        lam++;
        if (same(s, saved)) return true;
        if (lam == power) {
            saved = s;
            power *= 2;
            lam = 0;
        }
    }
    fprintf(stderr, "no end after %d tricks: %s/%s\n", MAX_TRICKS, x.c_str(), y.c_str());
    return false;
}

int main(int argc, char** argv) {
    if (argc != 4) {
        fprintf(stderr, "usage: expand_ranks DEALS OUTPUT THREADS\n");
        return 2;
    }
    std::vector<std::string> deals;
    std::ifstream in(argv[1]);
    std::string line;
    std::set<std::string> blanked;
    while (std::getline(in, line)) {
        if (line.empty() || line[0] == '#') continue;
        // Deals with the same courts in the same places give the same results.
        std::string b = line;
        for (char& c : b)
            if (c == 'Q' || c == 'K' || c == 'A') c = 'X';
        if (blanked.insert(b).second) deals.push_back(line);
    }
    std::set<std::string> found;
    std::mutex lock;
    long long games = 0;
#pragma omp parallel for schedule(dynamic, 1) num_threads(atoi(argv[3])) reduction(+ : games)
    for (long long i = 0; i < (long long)deals.size(); i++) {
        std::string d = deals[i], ranks;
        std::vector<int> places;
        for (int p = 0; p < (int)d.size(); p++)
            if (d[p] == 'Q' || d[p] == 'K' || d[p] == 'A') {
                places.push_back(p);
                ranks += d[p];
            }
        std::sort(ranks.begin(), ranks.end(), [](char u, char v) { return pen(u) < pen(v); });
        size_t cut = d.find('/');
        std::vector<std::string> mine;
        do {
            for (size_t k = 0; k < places.size(); k++) d[places[k]] = ranks[k];
            games++;
            if (infinite(d.substr(0, cut), d.substr(cut + 1))) mine.push_back(d);
        } while (std::next_permutation(ranks.begin(), ranks.end(), [](char u, char v) { return pen(u) < pen(v); }));
        std::lock_guard<std::mutex> guard(lock);
        found.insert(mine.begin(), mine.end());
    }
    std::ofstream out(argv[2]);
    for (const std::string& d : found) out << d << "\n";
    printf("deals %zu after grouping by court places, games %lld, infinite %zu\n", deals.size(), games, found.size());
    return 0;
}

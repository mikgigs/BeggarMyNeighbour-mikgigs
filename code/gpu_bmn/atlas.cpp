// Atlas: ALL cycles of a pack at one deck size, reachable or not, by brute force over every position (CPU).
// A position is (leader's hand, other hand) at the start of a trick. A position on a cycle satisfies the pile-tail
// lemma for both hands (each hand ends with a court X followed by exactly PEN(X) blanks, or is at most 4 blanks), so
// only those are played. Each one is played until the game ends, returns to the start (then the start is on a
// cycle), or enters another cycle (Brent); a cycle is recorded only from its smallest position, so once.
// Resumable: the work is cut into NCHUNK chunks (by the index of the court places); each finished chunk writes
// OUTDIR/n<N>_c<k>.txt (cycles: key tricks smallest closest) and OUTDIR/n<N>_c<k>.done; done chunks are skipped.
// Usage: atlas.exe COURTS N OUTDIR [THREADS] [NCHUNK]      e.g. atlas.exe JJQQKKAA 24 atlas2 14 256
#include <algorithm>
#include <atomic>
#include <cstdio>
#include <cstring>
#include <fstream>
#include <mutex>
#include <string>
#include <thread>
#include <vector>
#include <sys/stat.h>

static int PEN[128];
struct Hand { char c[128]; int h, len; };   // circular buffer, capacity 128 (n <= 64)
static inline char at(const Hand& x, int i) { return x.c[(x.h + i) & 127]; }
static inline void push(Hand& x, char ch) { x.c[(x.h + x.len) & 127] = ch; x.len++; }
static inline char pop(Hand& x) { char ch = x.c[x.h]; x.h = (x.h + 1) & 127; x.len--; return ch; }
struct St { Hand a, b; };                    // a = leader
static bool eq(const St& x, const St& y) {
    if (x.a.len != y.a.len || x.b.len != y.b.len) return false;
    for (int i = 0; i < x.a.len; i++) if (at(x.a, i) != at(y.a, i)) return false;
    for (int i = 0; i < x.b.len; i++) if (at(x.b, i) != at(y.b, i)) return false;
    return true;
}
static std::string str(const Hand& x) { std::string s; for (int i = 0; i < x.len; i++) s += at(x, i); return s; }
// one trick; returns false if the game ends
static bool trick(St& s) {
    Hand* hd[2] = {&s.a, &s.b}; char pile[128]; int np = 0; int p = 0; bool battle = false; int tp = 1;
    while (tp > 0) {
        if (hd[p]->len == 0) return false;
        char ch = pop(*hd[p]); pile[np++] = ch;
        if (ch == '-') { if (battle) tp--; else p ^= 1; }
        else { battle = true; tp = PEN[(int)ch]; p ^= 1; }
    }
    int w = p ^ 1;
    for (int i = 0; i < np; i++) push(*hd[w], pile[i]);
    if (s.a.len == 0 || s.b.len == 0) return false;
    if (w == 1) std::swap(s.a, s.b);
    return true;
}
static bool tail_ok(const char* h, int len) {
    int i = len - 1; while (i >= 0 && h[i] == '-') i--;
    int nb = len - 1 - i;
    if (i < 0) return nb <= 4;
    return nb == PEN[(int)h[i]];
}
static bool less_st(const St& x, const St& y) {      // order of (leader string, other string), as Python tuples
    std::string xa = str(x.a), ya = str(y.a);
    if (xa != ya) return xa < ya;
    return str(x.b) < str(y.b);
}

int main(int argc, char** argv) {
    if (argc < 4) { fprintf(stderr, "usage: atlas COURTS N OUTDIR [THREADS] [NCHUNK]\n"); return 1; }
    PEN['-'] = 0; PEN['J'] = 1; PEN['Q'] = 2; PEN['K'] = 3; PEN['A'] = 4;
    std::string courts = argv[1]; int n = atoi(argv[2]); std::string outdir = argv[3];
    int threads = argc > 4 ? atoi(argv[4]) : 14, nchunk = argc > 5 ? atoi(argv[5]) : 256;
    int k = (int)courts.size();
    std::sort(courts.begin(), courts.end());
    std::vector<std::string> perms; std::string c = courts;
    do perms.push_back(c); while (std::next_permutation(c.begin(), c.end()));
    std::atomic<int> next{0}; std::mutex mu;
    auto work = [&]() {
        for (;;) {
            int ch = next++;
            if (ch >= nchunk) return;
            std::string base = outdir + "/n" + std::to_string(n) + "_c" + std::to_string(ch);
            struct stat sb; if (stat((base + ".done").c_str(), &sb) == 0) continue;
            std::vector<std::string> found; long long played = 0, positions = 0;
            std::vector<int> pl(k); for (int i = 0; i < k; i++) pl[i] = i;
            long long idx = 0;
            for (;;) {
                if (idx % nchunk == ch) {
                    for (const std::string& pm : perms) {
                        char deck[128]; for (int i = 0; i < n; i++) deck[i] = '-';
                        for (int i = 0; i < k; i++) deck[pl[i]] = pm[i];
                        for (int h = 1; h < n; h++) {
                            positions++;
                            if (!tail_ok(deck, h) || !tail_ok(deck + h, n - h)) continue;
                            played++;
                            St S; S.a.h = S.b.h = 0; S.a.len = S.b.len = 0;
                            for (int i = 0; i < h; i++) push(S.a, deck[i]);
                            for (int i = h; i < n; i++) push(S.b, deck[i]);
                            St X = S, tort = S; long long power = 1, lam = 0, steps = 0; bool oncyc = false;
                            while (steps < 50000000LL) {
                                if (!trick(X)) break;
                                steps++;
                                if (eq(X, S)) { oncyc = true; break; }
                                if (eq(X, tort)) break;               // another cycle, without the start
                                if (++lam == power) { tort = X; power *= 2; lam = 0; }
                            }
                            if (!oncyc) continue;
                            // the start is on a cycle of `steps` tricks; record it only if the start is its smallest position
                            St Y = S; bool smallest = true; int mn = 1 << 30, mx = 0;
                            for (long long t = 0; t < steps; t++) {
                                int sm = std::min(Y.a.len, Y.b.len); mn = std::min(mn, sm); mx = std::max(mx, sm);
                                if (t > 0 && less_st(Y, S)) { smallest = false; break; }
                                trick(Y);
                            }
                            if (smallest)
                                found.push_back(str(S.a) + "/" + str(S.b) + " " + std::to_string(steps) + " " +
                                                std::to_string(mn) + " " + std::to_string(mx));
                        }
                    }
                }
                idx++;
                int i = k - 1; while (i >= 0 && pl[i] == n - k + i) i--;
                if (i < 0) break;
                pl[i]++; for (int j = i + 1; j < k; j++) pl[j] = pl[j - 1] + 1;
            }
            { std::ofstream f(base + ".txt"); f << "# positions " << positions << " played " << played << "\n";
              for (auto& s : found) f << s << "\n"; }
            { std::ofstream f(base + ".done"); f << "ok\n"; }
            std::lock_guard<std::mutex> lk(mu);
            printf("n=%d chunk %d done: %lld positions, %lld played, %zu cycles\n", n, ch, positions, played, found.size());
            fflush(stdout);
        }
    };
    std::vector<std::thread> T; for (int t = 0; t < threads; t++) T.emplace_back(work);
    for (auto& t : T) t.join();
    return 0;
}
